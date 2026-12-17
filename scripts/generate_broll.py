#!/usr/bin/env python3
"""Generate B-Roll through ClipIt's current 720p B-Roll pipeline.

Usage:
  python generate_broll.py --clip-id <id> --start <s> --end <s>
  (--prompt <prompt> | --concept-index <n>)
  [--mode single_image|text_to_video|reference_to_video|continue_video]
  [--duration 4..30] [--resolution 720p] [--aspect-ratio 16:9|9:16|1:1|4:3|3:4|21:9]
  [--include-audio | --with-audio] [--audio-sync-mode none|native|copy_exact]
  [--reference-image <ref> ...] [--reference-audio <ref> ...]
  [--source-pipeline-id <id>] [--context-window-sec 4..30]
  [--transition seamless|hard_cut] [--stitch-with-source]
  [--transition-description <desc>] [--wait]

B-Roll renders at 720p and is silent by default. Enabling --include-audio
carries no 2x multiplier (billed at the same per-second video rate as silent).
start_end_frame is deprecated; use reference_to_video with --reference-image.
"""

import argparse
import json
from clipper_client import ClipperClient, print_json, main_wrapper

VALID_MODES = ["single_image", "text_to_video", "reference_to_video", "continue_video"]
VALID_ASPECT_RATIOS = ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]
VALID_AUDIO_SYNC_MODES = ["none", "native", "copy_exact"]
VALID_TRANSITIONS = ["seamless", "hard_cut"]
MAX_IMAGE_REFERENCES = 20
MAX_AUDIO_REFERENCES = 5


def _parse_json_reference(raw, expected_kind, default_role, source_keys, flag, parser):
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        parser.error(f"{flag} must be valid JSON when starting with '{{': {exc}")
    if not isinstance(data, dict):
        parser.error(f"{flag} JSON value must be an object")
    ref = dict(data)
    kind = ref.get("kind", expected_kind)
    if kind != expected_kind:
        parser.error(f"{flag} kind must be '{expected_kind}'")
    ref["kind"] = expected_kind
    role = ref.get("role", default_role)
    if not isinstance(role, str) or not role.strip():
        parser.error(f"{flag} role must be a non-empty string")
    ref["role"] = role.strip()
    supplied = [key for key in source_keys if isinstance(ref.get(key), str) and ref[key].strip()]
    if len(supplied) != 1:
        parser.error(f"{flag} must supply exactly one of: {', '.join(source_keys)}")
    return ref


def _parse_image_reference(raw, index, parser):
    value = raw.strip()
    if not value:
        parser.error("--reference-image cannot be empty")
    default_role = f"image_{index}"
    if value.startswith("{"):
        ref = _parse_json_reference(
            value, "image", default_role, ("assetId", "pipelineId", "clipId", "url"), "--reference-image", parser
        )
        if "frame" in ref and ref["frame"] not in ("start", "last"):
            parser.error("--reference-image frame must be 'start' or 'last'")
        if "timestampSec" in ref:
            ts = ref["timestampSec"]
            if isinstance(ts, bool) or not isinstance(ts, (int, float)) or ts < 0:
                parser.error("--reference-image timestampSec must be a non-negative number")
        return ref
    ref = {"kind": "image", "role": default_role}
    if value.startswith("url:"):
        target = value[4:].strip()
        if not target:
            parser.error("--reference-image url: target cannot be empty")
        ref["url"] = target
    elif value.startswith(("https://", "http://", "/objects/")):
        ref["url"] = value
    elif value.startswith("asset:"):
        target = value[6:].strip()
        if not target:
            parser.error("--reference-image asset: target cannot be empty")
        ref["assetId"] = target
    elif value.startswith("pipeline:"):
        rest = value[9:].strip()
        parts = rest.rsplit(":", 1)
        if len(parts) == 2 and parts[1] in ("start", "last"):
            pipeline_id, frame = parts[0].strip(), parts[1]
            if not pipeline_id:
                parser.error("--reference-image pipeline: ID cannot be empty")
            ref["pipelineId"] = pipeline_id
            ref["frame"] = frame
        else:
            if not rest:
                parser.error("--reference-image pipeline: ID cannot be empty")
            ref["pipelineId"] = rest
    elif value.startswith("clip:"):
        rest = value[5:].strip()
        if "@" in rest:
            clip_id, ts_raw = rest.rsplit("@", 1)
            clip_id = clip_id.strip()
            if not clip_id:
                parser.error("--reference-image clip: ID cannot be empty")
            try:
                ts = float(ts_raw)
            except ValueError:
                parser.error("--reference-image clip timestamp must be numeric")
            if ts < 0:
                parser.error("--reference-image clip timestamp must be non-negative")
            ref["clipId"] = clip_id
            ref["timestampSec"] = int(ts) if ts.is_integer() else ts
        else:
            if not rest:
                parser.error("--reference-image clip: ID cannot be empty")
            ref["clipId"] = rest
    else:
        ref["assetId"] = value
    return ref


def _parse_audio_reference(raw, index, parser):
    value = raw.strip()
    if not value:
        parser.error("--reference-audio cannot be empty")
    default_role = f"audio_{index}"
    if value.startswith("{"):
        ref = _parse_json_reference(
            value, "audio", default_role, ("assetId", "audioGenerationId", "url"), "--reference-audio", parser
        )
        if "startSec" in ref:
            start_sec = ref["startSec"]
            if isinstance(start_sec, bool) or not isinstance(start_sec, (int, float)) or start_sec < 0:
                parser.error("--reference-audio startSec must be a non-negative number")
        if "endSec" in ref:
            end_sec = ref["endSec"]
            if isinstance(end_sec, bool) or not isinstance(end_sec, (int, float)) or end_sec <= 0:
                parser.error("--reference-audio endSec must be a positive number")
        return ref
    ref = {"kind": "audio", "role": default_role}
    if value.startswith("url:"):
        target = value[4:].strip()
        if not target:
            parser.error("--reference-audio url: target cannot be empty")
        ref["url"] = target
    elif value.startswith(("https://", "http://", "/objects/")):
        ref["url"] = value
    elif value.startswith("asset:"):
        target = value[6:].strip()
        if not target:
            parser.error("--reference-audio asset: target cannot be empty")
        ref["assetId"] = target
    elif value.startswith("generation:"):
        target = value[11:].strip()
        if not target:
            parser.error("--reference-audio generation: ID cannot be empty")
        ref["audioGenerationId"] = target
    elif value.startswith("audio-generation:"):
        target = value[17:].strip()
        if not target:
            parser.error("--reference-audio audio-generation: ID cannot be empty")
        ref["audioGenerationId"] = target
    else:
        ref["assetId"] = value
    return ref


def _normalize_number(value):
    return int(value) if float(value).is_integer() else value


@main_wrapper
def main():
    parser = argparse.ArgumentParser(description="Generate B-Roll")
    parser.add_argument("--clip-id", required=True, help="Clip ID")
    parser.add_argument("--start", type=float, required=True, help="B-Roll start time within clip (seconds)")
    parser.add_argument("--end", type=float, required=True, help="B-Roll end time within clip (seconds)")
    parser.add_argument("--prompt", help="Custom visual prompt (overrides plan concepts)")
    parser.add_argument("--concept-index", type=int, help="Index from plan_broll output to use")
    parser.add_argument("--mode", default="single_image", choices=VALID_MODES)
    parser.add_argument("--duration", type=int, default=5, help="Generated video duration in seconds (4-30)")
    parser.add_argument("--resolution", default="720p", choices=["720p"], help="Output resolution (all tiers render at 720p)")
    parser.add_argument("--aspect-ratio", choices=VALID_ASPECT_RATIOS, help="Optional output aspect ratio")
    parser.add_argument(
        "--include-audio",
        "--with-audio",
        dest="include_audio",
        action="store_true",
        help="Include generated audio (no 2x multiplier; same per-second video rate as silent)",
    )
    parser.add_argument(
        "--audio-sync-mode",
        default="none",
        choices=VALID_AUDIO_SYNC_MODES,
        help="Audio sync mode (default: none; copy_exact requires reference_to_video + --include-audio + image & audio refs)",
    )
    parser.add_argument(
        "--reference-image",
        action="append",
        default=[],
        help="Repeatable image reference (up to 20): asset ID, /objects/... or https:// URL, asset:<id>, pipeline:<id>[:start|:last], clip:<id>@<sec>, or JSON object",
    )
    parser.add_argument(
        "--reference-audio",
        action="append",
        default=[],
        help="Repeatable audio reference (up to 5): asset ID, /objects/... or https:// URL, asset:<id>, generation:<id>, or JSON object",
    )
    parser.add_argument("--source-pipeline-id", help="Required for continue_video: source B-Roll pipeline ID to extend")
    parser.add_argument(
        "--context-window-sec",
        type=float,
        default=None,
        help="For continue_video: trailing seconds of source video fed as context (4-30, default 8; billed alongside new duration)",
    )
    parser.add_argument(
        "--transition",
        default="seamless",
        choices=VALID_TRANSITIONS,
        help="For continue_video: transition from the source tail (seamless or hard_cut)",
    )
    parser.add_argument(
        "--stitch-with-source",
        action="store_true",
        help="For continue_video: stitch the continuation onto the source video",
    )
    parser.add_argument("--transition-description", help="Optional motion or transition cue")
    parser.add_argument("--wait", action="store_true", help="Wait for generation to finish")
    args = parser.parse_args()

    if not 4 <= args.duration <= 30:
        parser.error("--duration must be between 4 and 30 seconds")
    if args.start < 0:
        parser.error("--start must be zero or greater")
    if args.end <= args.start:
        parser.error("--end must be greater than --start")
    if args.end - args.start > args.duration:
        parser.error("B-Roll placement (--end - --start) cannot exceed --duration")
    if not (args.prompt and args.prompt.strip()) and args.concept_index is None:
        parser.error("Provide either --prompt or --concept-index")
    if args.concept_index is not None and args.concept_index < 0:
        parser.error("--concept-index must be zero or greater")
    if args.context_window_sec is not None and not 4 <= args.context_window_sec <= 30:
        parser.error("--context-window-sec must be between 4 and 30 seconds")

    reference_images = [_parse_image_reference(raw, idx, parser) for idx, raw in enumerate(args.reference_image, start=1)]
    reference_audios = [_parse_audio_reference(raw, idx, parser) for idx, raw in enumerate(args.reference_audio, start=1)]

    if len(reference_images) > MAX_IMAGE_REFERENCES:
        parser.error(f"Supply at most {MAX_IMAGE_REFERENCES} --reference-image flags")
    if len(reference_audios) > MAX_AUDIO_REFERENCES:
        parser.error(f"Supply at most {MAX_AUDIO_REFERENCES} --reference-audio flags")
    if args.mode not in ("reference_to_video", "continue_video") and (reference_images or reference_audios):
        parser.error("--reference-image and --reference-audio require --mode reference_to_video or continue_video")
    if args.mode == "continue_video" and not args.source_pipeline_id:
        parser.error("--source-pipeline-id is required for continue_video mode")
    if args.mode != "continue_video" and (args.source_pipeline_id or args.stitch_with_source):
        parser.error("--source-pipeline-id and --stitch-with-source require --mode continue_video")
    if args.audio_sync_mode == "copy_exact":
        if args.mode == "continue_video":
            parser.error("--audio-sync-mode copy_exact is not supported with continue_video; use reference_to_video")
        if args.mode != "reference_to_video" or not args.include_audio or not reference_images or not reference_audios:
            parser.error(
                "--audio-sync-mode copy_exact requires --mode reference_to_video, --include-audio, "
                "at least one --reference-image, and at least one --reference-audio"
            )

    body = {
        "clipId": args.clip_id,
        "startTimeInClip": args.start,
        "endTimeInClip": args.end,
        "mode": args.mode,
        "durationSeconds": args.duration,
        "resolution": args.resolution,
        "includeAudio": bool(args.include_audio),
        "audioSyncMode": args.audio_sync_mode,
    }
    if args.aspect_ratio:
        body["aspectRatio"] = args.aspect_ratio
    if args.prompt and args.prompt.strip():
        body["promptOverride"] = args.prompt.strip()
    if args.concept_index is not None:
        body["conceptIndex"] = args.concept_index
    if args.transition_description:
        body["transitionDescription"] = args.transition_description
    if reference_images:
        body["referenceImages"] = reference_images
    if reference_audios:
        body["referenceAudios"] = reference_audios
    if args.mode == "continue_video":
        body["sourceVideo"] = {"kind": "video", "pipelineId": args.source_pipeline_id.strip()}
        body["contextWindowSec"] = _normalize_number(args.context_window_sec if args.context_window_sec is not None else 8)
        body["transition"] = args.transition
        body["stitchWithSource"] = bool(args.stitch_with_source)

    client = ClipperClient()
    response = client.post(f"/api/v1/clips/{args.clip_id}/broll/generate", body)

    if args.wait and response.get("jobId"):
        job = client.wait_for_job(response["jobId"], timeout=600)
        print_json(job)
    else:
        print_json(response)


if __name__ == "__main__":
    main()
