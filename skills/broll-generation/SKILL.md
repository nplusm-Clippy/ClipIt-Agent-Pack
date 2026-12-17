---
name: clipper-broll-generation
description: Plan, generate, inspect, and apply ClipIt 720p B-Roll overlays across single-image, text-to-video, reference-to-video, and video-continuation modes.
license: MIT
metadata:
  version: "2.0.0"
  tags: [Video, ClipIt, B-Roll, AI Video, Overlay, Reference-to-Video, Continue Video]
  hermes:
    tags: [Video, ClipIt, B-Roll, AI Video, Overlay, Reference-to-Video, Continue Video]
    requires_toolsets: [terminal]
---

# ClipIt B-Roll Generation

This is a generated standalone bundle. Resolve shell commands and `scripts/` paths from this installed skill directory, or use absolute paths to its bundled scripts; a repository checkout is not required. Python fallbacks use [requirements.txt](requirements.txt). Install those dependencies in your chosen Python environment before running a fallback. The ClipIt CLI and MCP remain the preferred transports.

Use with `clipit-operator`. Before generation, read [references/clipit-operator--media-prompting.md](references/clipit-operator--media-prompting.md) and [references/clipit-operator--media-qa.md](references/clipit-operator--media-qa.md). Prefer `clipit broll` or discovered MCP tools; use the Python scripts as REST fallbacks.

## When to Use

Use this skill when the user wants to:
- Add a story-relevant visual cutaway or overlay to a clip
- Plan multiple B-Roll concepts for a clip before committing to generation
- Animate a still frame (`single_image`) or generate directly from text (`text_to_video`)
- Direct continuity, multi-shot transformations, or lip-sync from references (`reference_to_video`)
- Extend an existing B-Roll clip seamlessly or with a hard cut (`continue_video`)

All B-Roll renders at **720p** with a flat-rate start still (only when `single_image` creates one) and flat per-second video billing. Generated B-Roll is **silent by default** so source clip audio stays authoritative; opt in with `--include-audio` (alias `--with-audio`) at the same per-second video rate (no 2x multiplier). Always plan first, read the live preflight estimate under an approved spend cap, and generate only approved concepts.

> **Deprecated mode:** `start_end_frame` is deprecated and rejected on new requests. Use `reference_to_video` with two `--reference-image` handles (for example `@Image1` opening look and `@Image2` closing beat) and describe the transition in the prompt.

## Quick Reference

| Operation | Preferred path | REST fallback |
|-----------|----------------|---------------|
| Plan concepts | `clipit broll plan <clipId> --count 3 --confirm --json` | `scripts/plan_broll.py --clip-id <id> --count 3` |
| Generate B-Roll | `clipit broll generate <clipId> --concept-index <n> --confirm --max-credits <cap> --json` | `scripts/generate_broll.py --clip-id <id> --start <s> --end <s> --prompt "..."` |
| Extend / continue video | discovered `planContinueVideo` / `generateContinueVideo` MCP or CLI tool | `scripts/generate_broll.py --mode continue_video --source-pipeline-id <id> ...` |
| Wait/resume | `clipit jobs wait <jobId> --stream` | `scripts/wait_for_job.py --job-id <id>` |

## Modes & Procedure

### 1. Plan Concepts First

1. Read the target clip and transcript, identifying the spoken moment and editorial purpose.
2. Run `clipit broll plan <clipId> --count 3 --confirm --json` or `python scripts/plan_broll.py --clip-id clip_xyz --count 3 --theme "technology" --wait`.
3. Present each concept with clip-local placement, mode, and intent. Preflight its exact cost and obtain approval under `--max-credits`.

### 2. Single Image Mode (`single_image`, default)

Generates one flat-rate start still (unless a start image is already supplied via API) and animates it into a 4-30 second 720p clip (9,964-character hard prompt cap; describe motion rather than redescribing frame 1).

```bash
python scripts/generate_broll.py --clip-id clip_xyz --start 10 --end 15 \
  --prompt "Slow dolly toward a sunlit desk with an open notebook" \
  --mode single_image --duration 5 --wait
```

### 3. Text-to-Video Mode (`text_to_video`)

Skips still generation and renders a 4-30 second 720p video directly from the prompt.

```bash
python scripts/generate_broll.py --clip-id clip_xyz --start 10 --end 18 \
  --prompt "Wide tracking shot through a quiet modern greenhouse at dawn" \
  --mode text_to_video --duration 8 --wait
```

### 4. Reference-to-Video & Lip-Sync (`reference_to_video`)

Accepts up to 20 `--reference-image` handles (`@Image1`, `@Image2`, ...) and up to 5 `--reference-audio` handles (`@Audio1`, ...). **No `@VideoN` references** (use `scene-alter` for video references). Use for subject/product consistency, transitions that previously used `start_end_frame`, or default lip-sync (`--include-audio --audio-sync-mode copy_exact`). For `copy_exact`, place the exact sentence `Copy the audio from @Audio1 as is.` at the **end** of the prompt. Use `planLipSyncVideo` / `generateLipSyncVideo` only as a narrow fallback for continuous `> 6s` takes locked verbatim to an unedited external master audio file.

```bash
python scripts/generate_broll.py --clip-id clip_xyz --start 10 --end 18 \
  --mode reference_to_video --duration 8 \
  --reference-image asset_opening --reference-image asset_closing \
  --prompt "Smooth time-lapse morph from @Image1 empty morning studio to @Image2 active afternoon session" \
  --wait
```

For exact-audio lip-sync:

```bash
python scripts/generate_broll.py --clip-id clip_xyz --start 0 --end 6 \
  --mode reference_to_video --duration 6 \
  --include-audio --audio-sync-mode copy_exact \
  --reference-image asset_speaker --reference-audio generation:aud_123 \
  --prompt "Medium close-up of @Image1 speaking calmly to camera. Copy the audio from @Audio1 as is." --wait
```

### 5. Continue Video (`continue_video`)

Extends an existing B-Roll pipeline (`--source-pipeline-id`) by feeding its trailing `--context-window-sec` (4-30s, default 8s) as visual context. Describe **only what happens next**. Returns **only the new clip** unless `--stitch-with-source` is set. Supports `--transition seamless` (default) or `hard_cut` and optional references. `copy_exact` is not supported in `continue_video`; use `reference_to_video` instead.

```bash
python scripts/generate_broll.py --clip-id clip_xyz --start 15 --end 20 \
  --mode continue_video --source-pipeline-id broll_abc123 \
  --context-window-sec 8 --duration 5 --transition seamless \
  --prompt "Camera pulls back gently as the speaker picks up the espresso cup" --wait
```

## Generation Options (`POST /api/v1/clips/{clip_id}/broll/generate`)

- `--mode` — `single_image` (default), `text_to_video`, `reference_to_video`, or `continue_video`
- `--duration` — integer `4` to `30` seconds (default `5`); sent as `durationSeconds`
- `--resolution` — `720p` (all requested tiers render at `720p`)
- `--aspect-ratio` — optional `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, or `21:9`
- `--include-audio` (alias `--with-audio`) — sets `includeAudio: true` (same per-second rate; no 2x multiplier)
- `--audio-sync-mode` — `none` (default), `native`, or `copy_exact`
- `--reference-image` (repeatable, max 20) — emits `referenceImages[]` (`{kind: "image", role, ...}`). Accepts an asset ID, `/objects/...` or `https://` URL, `asset:<id>`, `pipeline:<id>[:start|:last]`, `clip:<id>@<sec>`, or a JSON object matching the schema.
- `--reference-audio` (repeatable, max 5) — emits `referenceAudios[]` (`{kind: "audio", role, ...}`). Accepts an asset ID, `/objects/...` or `https://` URL, `asset:<id>`, `generation:<id>`, or a JSON object matching the schema.
- `--source-pipeline-id` — required for `continue_video`; emits `sourceVideo: {kind: "video", pipelineId}`
- `--context-window-sec` — `4` to `30` (default `8`) for `continue_video`; emits `contextWindowSec`
- `--transition` — `seamless` (default) or `hard_cut` for `continue_video`
- `--stitch-with-source` — sets `stitchWithSource: true` for `continue_video`
- `--concept-index` / `--prompt` — supply one (`conceptIndex` from `scripts/plan_broll.py` or `promptOverride`)

## Billing Structure

| Mode | Billable components | Notes |
|------|---------------------|-------|
| `single_image` | 1 flat-rate still + `durationSeconds` × per-second 720p video rate | Still is skipped if a start image is already supplied |
| `text_to_video` | `durationSeconds` × per-second 720p video rate | No still fee |
| `reference_to_video` | `durationSeconds` × per-second 720p video rate | Includes `copy_exact` lip-sync |
| `continue_video` | `(contextWindowSec + durationSeconds)` × per-second 720p video rate | Both input context tail and new output seconds are billed |

Audio (`--include-audio` / `--with-audio`) adds **no 2x multiplier**. Never quote a remembered `$CLIP` price table; always read the live plan/preflight estimate for the active account and obtain approval under `--max-credits`.

## Pitfalls

- **Planning is not approval.** Present the live estimate and cap before generation.
- **Resume the same job.** Use the returned `jobId`; unchanged progress alone is not failure.
- **`start_end_frame` is rejected.** Migrate two-frame transitions to `reference_to_video`.
- **Placement cannot exceed duration.** `--end - --start` must be `<= --duration` and within the clip's duration.
- **Account for `continue_video` context billing.** Billed seconds equal context tail plus newly generated seconds.
- **Keep `copy_exact` strictly on `reference_to_video`.** It also requires `--include-audio`, at least one `--reference-image`, and at least one `--reference-audio`.
- **Protect real people.** Name identity, clothing, and action invariants and keep motion restrained.
- **Re-render after adding B-Roll.** The B-Roll overlay is applied during the next clip render. Use ClipIt CLI >=0.3.1 (`clipit clips render <clipId> --confirm --max-credits <approved-cap> --json`); retain the echoed `idempotencyKey` and pass `--idempotency-key <the echoed key>` for an exact retry. The frozen `scripts/render_clip.py` script omits `X-Idempotency-Key`, now required by `POST /api/v1/clips/:id/render`, and will fail with `PROCESSING_IDEMPOTENCY_KEY_REQUIRED`. Enterprise clips use the exact-delivery recipe.

## Verification

- **Plan succeeded:** Response contains a non-empty `concepts` array with `description`, `imagePrompt`, and `videoPrompt`.
- **Generation captured:** Job completed and state references the durable `imageUrl` (when applicable) and `videoUrl`.
- **Media QA passed:** Identity, anatomy, motion, continuity, audio sync (when enabled), crop, and prompt intent were inspected.
- **B-Roll visible in render:** Current render shows the overlay at the exact clip-local start/end with expected source audio balance.

## Bundled Support Files

Generated from canonical Agent Pack sources; do not edit these copies.

- [references/LICENSE](references/LICENSE)
- [references/clipit-operator--media-prompting.md](references/clipit-operator--media-prompting.md)
- [references/clipit-operator--media-qa.md](references/clipit-operator--media-qa.md)
- [requirements.txt](requirements.txt)
- [scripts/clipper_client.py](scripts/clipper_client.py)
- [scripts/generate_broll.py](scripts/generate_broll.py)
- [scripts/plan_broll.py](scripts/plan_broll.py)
- [scripts/render_clip.py](scripts/render_clip.py)
- [scripts/wait_for_job.py](scripts/wait_for_job.py)
- [references/bundle-manifest.json](references/bundle-manifest.json)
