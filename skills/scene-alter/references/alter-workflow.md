# Selected-Section Alter Workflow

## Selection gate

Prefer the editor's selected-block context, an explicit bounded clip-local range, or a standalone `sourceVideoAssetId`. The current Alter contract (Meta Muse Video 2 V2V) requires **`4–30s`** (`< 4s` is rejected; fractional durations round up to integer generation and trim back) and supports `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, and `21:9` (omit `aspectRatio` to match `@Video1`).

If timed or multi-subject reframing makes the selected input unsupported, do not silently flatten it. Explain the conflict and choose a supported current state only with the user's direction.

## Analyze

Use `analyzeAlterSelection` to capture:

- source/clip/timeline time interpretation;
- selected first and last frames;
- duration/aspect/mode constraints;
- existing overlapping Alter layers;
- identity, objects, action, camera, and lighting to preserve.

If the user asks for several transformations, split them into independent ranges/generations.

## Plan

`planVideoAlter` is read-only. The plan should prove:

- the exact selected range;
- one requested visual delta;
- preservation instruction ending “Keep everything else the same.”;
- single-tier `720p` output (upscaled on export), optional multimodal refs (`@Video2`–`@Video5` `>= 4s` each, total video `<= 30s`; up to 20 `@ImageN`; up to 5 `@AudioN`), and two-sided billing (`input + output` video seconds);
- whether the result should be applied;
- overlap replacement behavior;
- `preserveOriginalAudio` (defaults to `true`);
- current estimate and approval cap.

Do not regenerate merely to see the cost. Use the plan.

## Generate and resume

Submit the exact approved plan fields once. Record the generation ID. Poll `getVideoAlterStatus`; do not create a second generation after a timeout or unchanged status until the first is proved failed/nonexistent.

## Inspect before apply

At matching timestamps, compare source/output for:

- requested change;
- each real person's identity, anatomy, age appearance, skin tone, hair, clothing, eyeline, and action;
- camera, framing, timing, lighting, objects, text/logos, and background elements that were not targeted;
- temporal flicker, morphing, discontinuity, or new subjects;
- first/last-frame continuity into surrounding source;
- unchanged source audio.

Fail if more than the requested delta changes materially.

## Apply, adjust, revert

Use one reversible Alter replacement layer. Default to replacing overlapping attempts. After application, inspect layer ID, start, duration, enabled state, fades, and `preserveOriginalAudio` in current state.

Use `updateVideoAlterLayer` for supported free timing/enabled/fade/mix adjustments. These do not repair a visually bad generation. Use `revertVideoAlter` to restore the original section, then verify the layer is absent/disabled and original picture/audio are current.

## Handoff state

```text
clip and selected range:
plan identity and approved cap:
generation ID/status:
QA status/findings:
layer ID/application state:
source audio verified:
current render/export stale or refreshed:
```
