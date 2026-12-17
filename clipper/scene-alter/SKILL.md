---
name: clipper-scene-alter
description: Plan, generate, inspect, apply, adjust, or revert a selected-section or standalone visual Alter in ClipIt using the current Meta Muse Video 2 V2V pipeline (4-30s, 720p) while preserving identity, timing, framing, and source audio. Use when changing what happens inside a bounded video section or standalone video asset.
license: MIT
metadata:
  version: "2.0.0"
  tags: [ClipIt, Scene Alter, Video Edit, Meta Muse Video 2, Generative Video]
  hermes:
    tags: [ClipIt, Scene Alter, Video Edit, Meta Muse Video 2, Generative Video]
    requires_toolsets: [terminal]
---

# ClipIt Scene Alter

Use with `clipit-operator`. Before planning, read:

- [alter-workflow.md](references/alter-workflow.md)
- [../clipit-operator/references/media-prompting.md](../clipit-operator/references/media-prompting.md)
- [../clipit-operator/references/media-qa.md](../clipit-operator/references/media-qa.md)
- [../clipit-operator/references/time-and-state.md](../clipit-operator/references/time-and-state.md)

## Operating loop

1. Resolve one valid selected block or explicit clip-local range; inspect current Alter layers.
2. Reduce the request to one coherent visual delta and name preservation invariants.
3. Describe and call `planVideoAlter`; inspect normalized range, model instruction, capability limits, and live estimate.
4. Present exact range, mode, application behavior, source-audio policy, and capped estimate for approval.
5. Call `generateVideoAlter` once with the approved fields and confirmation.
6. Save the generation ID and use `getVideoAlterStatus` to wait/resume.
7. Compare source and result at matching timestamps before applying.
8. If requested, apply one reversible replacement layer; re-read it and run timeline/audio/delivery QA.

## Tool family

Current discovery hints include:

- `analyzeAlterSelection`
- `planVideoAlter`
- `generateVideoAlter`
- `getVideoAlterStatus`
- `applyVideoAlter`
- `updateVideoAlterLayer`
- `revertVideoAlter`

Describe live schemas before execution.

## Non-negotiables

- Duration must be **`4–30s`** (ranges under `4s` are rejected; fractional ranges generate at `ceil(duration)` integer seconds and trim back automatically). Output renders at `720p` (upscaled on export); omit `aspectRatio` to match `@Video1`, or pick `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, or `21:9`.
- **Two-sided billing:** both input video seconds (including optional extra `@Video2`–`@Video5` refs) and output seconds are billed at the per-second video rate. Check the live quote from `planVideoAlter`.
- Supports standalone `sourceVideoAssetId` (no clip required) and optional multimodal references (up to 4 extra `@Video2`–`@Video5` clips `>= 4s` each with total video inputs `<= 30s`, up to 20 `@ImageN`, up to 5 `@AudioN`).
- One visual change per generation.
- Real-person identity, body, clothing, action, timing, camera, framing, and untouched scene elements remain source-authoritative.
- End the generation instruction with “Keep everything else the same.”
- `preserveOriginalAudio` defaults to `true` so source clip audio stays authoritative unless the user explicitly opts out.
- Default to replacing overlapping Alter attempts instead of stacking them.
- Revert a bad layer rather than obscuring it with compensating generations.
- Provider success is not application or QA success.

## Completion

Report the selected range, generation/layer IDs, applied/reverted state, matching-timestamp QA, and source-audio verification. A queued or generated-but-unapplied Alter is not an edited clip.
