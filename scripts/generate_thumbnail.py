#!/usr/bin/env python3
"""Generate an AI thumbnail through ClipIt's Meta Muse Image 2 pipeline.

Usage:
  python generate_thumbnail.py --prompt <prompt> [--clip-id <id>]
  [--aspect-ratio 16:9] [--resolution 2K|4K]
  [--width <px> --height <px>]
  [--use-existing-thumbnail|--no-use-existing-thumbnail] [--wait]

With --clip-id: edits a frame from the clip (image-to-image).
Without --clip-id: generates from scratch (text-to-image).
Flat-rate single-tier quality regardless of resolution; --quality is deprecated.
"""

import argparse
import re
from clipper_client import ClipperClient, print_json, main_wrapper

ASPECT_RATIO_RE = re.compile(r"^[1-9][0-9]{0,4}:[1-9][0-9]{0,4}$")
MIN_DIMENSION = 64
MAX_DIMENSION = 14142


def _parse_aspect_ratio(value):
    cleaned = value.strip()
    if not ASPECT_RATIO_RE.match(cleaned):
        raise argparse.ArgumentTypeError("aspectRatio must be formatted as W:H using positive integers")
    width_str, height_str = cleaned.split(":", 1)
    ratio = int(width_str) / int(height_str)
    if ratio < 0.25 or ratio > 4.0:
        raise argparse.ArgumentTypeError("aspectRatio must be between 1:4 and 4:1")
    return cleaned


@main_wrapper
def main():
    parser = argparse.ArgumentParser(description="Generate thumbnail")
    parser.add_argument("--prompt", required=True, help="Description of the thumbnail")
    parser.add_argument("--clip-id", help="Clip to base the thumbnail on (image-to-image)")
    parser.add_argument(
        "--aspect-ratio",
        default="16:9",
        type=_parse_aspect_ratio,
        help="Target aspect ratio formatted as W:H between 1:4 and 4:1 (default: 16:9)",
    )
    parser.add_argument("--resolution", default="2K", choices=["2K", "4K"], help="Output tier (same flat rate)")
    parser.add_argument("--width", type=int, help="Optional explicit output width in pixels (64-14142; requires --height)")
    parser.add_argument("--height", type=int, help="Optional explicit output height in pixels (64-14142; requires --width)")
    parser.add_argument(
        "--quality",
        choices=["very_low", "low", "medium", "high", "auto"],
        help="Deprecated; ignored because Meta Muse Image 2 uses a flat-rate single tier",
    )
    parser.add_argument(
        "--use-existing-thumbnail",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Use the clip's current thumbnail/frame as an edit reference (default: true)",
    )
    parser.add_argument("--wait", action="store_true", help="Wait for generation to finish")
    args = parser.parse_args()

    if (args.width is None) != (args.height is None):
        parser.error("--width and --height must be supplied together")
    if args.width is not None and not (MIN_DIMENSION <= args.width <= MAX_DIMENSION):
        parser.error(f"--width must be between {MIN_DIMENSION} and {MAX_DIMENSION}")
    if args.height is not None and not (MIN_DIMENSION <= args.height <= MAX_DIMENSION):
        parser.error(f"--height must be between {MIN_DIMENSION} and {MAX_DIMENSION}")

    body = {
        "prompt": args.prompt,
        "aspectRatio": args.aspect_ratio,
        "resolution": args.resolution,
        "useExistingThumbnail": args.use_existing_thumbnail,
    }
    if args.width is not None:
        body["imageSize"] = {"width": args.width, "height": args.height}
    if args.quality:
        body["quality"] = args.quality
    if args.clip_id:
        body["clipId"] = args.clip_id

    client = ClipperClient()
    response = client.post("/api/v1/thumbnails", body)

    if args.wait and response.get("jobId"):
        job = client.wait_for_job(response["jobId"], timeout=120)
        print_json(job)
    else:
        print_json(response)


if __name__ == "__main__":
    main()
