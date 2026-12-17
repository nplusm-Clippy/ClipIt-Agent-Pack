# Media Prompting Contract

Contract version: `media-prompting-contract.v3`.

ClipIt owns provider selection, credentials, routing, and current capability controls. The agent supplies a typed creative intent through the live ClipIt tool schema; it does not call a remembered provider endpoint or invent a model option.

Before paid generation:

1. Name the asset purpose, destination, time range, and current source-of-truth media.
2. Choose the exact route from the matrix below (create, edit, T2V, I2V, R2V, continue, Alter V2V, lip-sync fallback, voiceover, or music).
3. Map every reference to one role using native `@ImageN`, `@VideoN`, or `@AudioN` tags (1-indexed, case-sensitive).
4. Name identity, product, logo, text, composition, timing, and audio invariants.
5. Keep provider prompt, provider controls, timeline placement, and mix controls separate.
6. Describe the live tool, plan/preflight, set a spend cap, and obtain confirmation.
7. Inspect the returned asset. Provider completion is not a QA pass.

Never invent a reference URL, brand asset, quote, voice identity, capability, price, or approval.

## Routing matrix

| Need | Route | Tool / endpoint hint |
| --- | --- | --- |
| Still image or thumbnail from scratch | `meta/muse-image-2` (fal) | `generateImage`, `generateThumbnails`, `createThumbnail` |
| Edit or composite existing image(s) (up to 10 `@ImageN`) | `meta/muse-image-2/edit` (fal) | Same tools with existing thumbnail or reference image(s) |
| New video scene without exact frame-1 lock (`4–30s`) | `meta/muse-video-2/text-to-video` (fal) | `planBRoll(mode="text_to_video")` — no still fee |
| Animate an exact frame-1 still (`4–30s`) | `meta/muse-video-2/image-to-video` (fal) | `planBRoll(mode="single_image")` |
| Consistent subject/style/two-frame transition, or default lip-sync (`4–30s`) | `meta/muse-video-2/reference-to-video` (fal) | `planBRoll(mode="reference_to_video")` |
| Extend an existing video (`4–30s` new + `4–30s` context tail) | `meta/muse-video-2/continue-video` (fal) | `planContinueVideo` / `generateContinueVideo` |
| Edit a clip section or standalone video asset (`4–30s`) | `meta/muse-video-2/video-to-video` (fal) | `planVideoAlter` / `generateVideoAlter` |
| Continuous `> 6s` take locked verbatim to an unedited external master audio file | `minimax/h3-max/lip-sync/image-to-video` (fal) | `planLipSyncVideo` / `generateLipSyncVideo` (narrow fallback only) |
| Spoken voiceover | `google/gemini-3.8-flash-tts` (Replicate) | `planVoiceover` / `generateVoiceover` |
| Music bed or song | `google/lyria-4` (Replicate) | `planMusicBed` / `generateMusicBed` |

`start_end_frame` is deprecated and rejected for new requests. Use `reference_to_video` with `@Image1` (opening) and `@Image2` (closing) instead.

## Meta Muse Image 2: thumbnails, stills, and edits

Current routes: `meta/muse-image-2` (create) and `meta/muse-image-2/edit` (edit/composite, up to 10 `@ImageN` references) on fal through ClipIt.

- Single flat-rate quality tier regardless of resolution (`2K` or `4K`) or legacy `quality` flags (deprecated).
- Supports any positive integer `W:H` aspect ratio from `1:4` through `4:1`, or explicit `imageSize` (`width` and `height` in pixels). Pass `preserveInputDimensions: true` on edits when matching the source frame size matters.
- Use native `@Image1`, `@Image2`, ... tags directly in prose when referencing supplied images (verified tighter identity lock than prose-only references).
- Quote required visible text verbatim and keep it short. Specify placement, hierarchy, and contrast.
- Never put `seed`, `quality`, `mask`, `aspect_ratio`, `resolution`, or `negative_prompt` control labels in prompt prose.

Prompt order:

```text
Intended use and mode:
Primary request:
Reference map (@Image1 = ..., @Image2 = ...):
Subject:
Scene/background:
Composition and crop-safe placement:
Camera/lens/depth:
Lighting:
Color/material/rendering style:
Exact visible text:
Invariants:
Avoid:
```

## Meta Muse Video 2: shared rules

All five Muse Video 2 endpoints output **single-tier `720p`, `24 fps`** video (final `1080p` delivery is upscaled on export) with **integer durations from `4` to `30` seconds**. There are no lower or higher generation resolution tiers.

- Generated B-Roll is **silent by default** (ClipIt strips audio when `includeAudio` is not `true`) so source audio remains authoritative.
- Opting in with `includeAudio: true` keeps the same per-second video rate (no `2x` audio multiplier).
- Keep `duration`, `resolution`, `aspect_ratio`, `seed`, `volume`, `ducking`, `fade`, and `negative_prompt` out of prompt prose; pass them as typed tool fields.
- Supported output aspect ratios: `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9`.

### Text-to-video (`meta/muse-video-2/text-to-video`)

Use for brand-new scenes that do not need an exact frame-1 still lock (skips still generation). Prompt cap: `10,000` characters. Describe shot objective, camera behavior, subject action, environment, optional timing beats (up to `30s`), optional dialogue/ambience/SFX (only when `includeAudio: true`), and invariants.

### Image-to-video (`meta/muse-video-2/image-to-video`)

Locks frame 1 from a generated Muse Image 2 still or an existing supplied `startImageAssetId` / `startImageUrl`. Hard prompt cap: **`9,964` characters** (exceeding returns `HTTP 422` at result fetch). Prompt motion and time structure; do not redescribe the static layout already in frame 1. For charts, slides, or UI already in the clip, prefer `useClipVisualReference: true` with `mode="single_image"`.

### Reference-to-video & default lip-sync (`meta/muse-video-2/reference-to-video`)

Use for consistent characters, products, logos, locations, styles, voices, two-frame transitions (replacing `start_end_frame`), and default talking/singing clips.

- Accepts up to **20 `@ImageN`** references and up to **5 `@AudioN`** references (`<= 30s`). **No `@VideoN` references** (use Alter V2V for video references).
- `audioSyncMode`:
  - `none` (default): silent output (audio stripped unless `includeAudio: true`).
  - `native`: newly generated dialogue/sound with optional `@Audio1` voice reference (requires `includeAudio: true`).
  - `copy_exact`: lip-sync/singing driven by `@Audio1` (requires `includeAudio: true`, at least one image reference, and at least one audio reference). **Place the exact sentence `Copy the audio from @Audio1 as is.` at the END of the prompt** (not the start).
- **Binary lip-sync routing rule:**
  - Use `reference_to_video` (`copy_exact`) for standalone `4–30s` talking/singing clips (using Muse's own tightly synced rendered audio), dynamic camera/scene choreography, and short `4–6s` cuts against an external track.
  - Because Muse resynthesizes audio neurally, it can drift past `6s` against an unedited external master track. Route continuous **`> 6s` takes locked verbatim to an unedited external master audio file** to the narrow fallback below.

### Continue video (`meta/muse-video-2/continue-video`)

Extends an existing video via `planContinueVideo` / `generateContinueVideo` (or `mode="continue_video"`).

- Describe **only what happens next**.
- Choose `4–30s` of new footage (`durationSeconds`) and `4–30s` of trailing source context (`contextWindowSec`, default `8s`). **Both context seconds and new seconds are billed** at the per-second video rate.
- `transition`: `seamless` (default) or `hard_cut`.
- Returns **only the new clip** unless `stitchWithSource: true` is set.
- **Never use `continue-video` with `copy_exact` lip-sync.** The endpoint ignores the audio-copy directive; use sequential `reference_to_video` chunks (or the narrow fallback below) instead.

### Video-to-video / Alter (`meta/muse-video-2/video-to-video`)

Edits a `4–30s` clip section or standalone `sourceVideoAssetId` (`@Video1` is the primary source).

- Supports optional multimodal references: up to **4 extra `@Video2`–`@Video5`** clips (each `>= 4s`; total across all video inputs including `@Video1` must be `<= 30s`), up to **20 `@ImageN`**, and up to **5 `@AudioN`**.
- Fractional clip ranges (for example `4.2s`) generate at `ceil(duration)` integer seconds and trim back automatically.
- `preserveOriginalAudio` defaults to `true` so source audio remains authoritative unless explicitly replaced.
- **Both input video seconds (including extra `@VideoN` refs) and output seconds are billed.**
- Request one coherent visual delta per call, omit `aspectRatio` to match `@Video1`, and end with the exact sentence:

```text
<Requested visual change>. Preserve <identity, timing, camera, framing, lighting, and untouched elements>. Avoid <specific likely drift>. Keep this as one continuous shot with the same timing and framing. Keep everything else the same.
```

## Narrow lip-sync fallback (`minimax/h3-max/lip-sync/image-to-video`)

Use `planLipSyncVideo` / `generateLipSyncVideo` **only** when a continuous take longer than `6s` must stay locked verbatim to an unedited external master audio file (such as a music-video verse/chorus or fixed voiceover bed). Never invoke it for general B-Roll, Alter, or standalone talking clips where Muse Video 2 R2V's own audio is used.

## Gemini 3.8 Flash TTS: voiceover

Current route: `google/gemini-3.8-flash-tts` on Replicate through ClipIt.

Keep the literal spoken words in `text`. Put performance direction (voice profile, scene, delivery, emphasis, minimal pronunciation hints, restraints) only in `prompt`. Select an allowlisted `voice` and matching BCP-47 `language_code` from live capabilities. Do not imitate a living person's or private individual's voice.

## Google Lyria 4: music

Current route: `google/lyria-4` on Replicate through ClipIt (100% of music generation).

- **Flat per-generation rate** (never quote a remembered price; read the live preflight quote).
- Soft target duration is **`45–300s`** (requests under `45s` generate roughly `45s` with `willTrimOnTimeline: true` and trim/fade on the timeline). Actual length varies naturally with phrasing.
- **`lyrics` are optional even for vocal tracks** — omit `lyrics` to let the model write them, or supply structured `[Intro]`, `[Verse]`, `[Chorus]`, `[Bridge]`, `[Outro]` lyrics. Default to `instrumental: true` under dialogue.
- Supports `audioFormat` (`mp3` or `wav`), `seed`, and one optional **purely instrumental** reference audio (`referenceAudioMode`: `build_around` or `style_reference`). **Singing, speech, or humming in reference audio fails with `E006`.**
- Describe genre, era/region, musical key, BPM/tempo range, mood, instruments, groove, production texture, section energy curve, and exclusions. Do not name a living artist as a style target.
- Keep provider style/lyrics and ClipIt timeline mix controls separate (placement, volume, loop, fades, ducking).

## Real-person continuity checklist

For every referenced real person:

- identify which supplied media owns identity;
- preserve face geometry, skin tone, age appearance, hair, body proportions, clothing, accessories, and handedness where visible;
- preserve object count, interaction, eyeline, and screen direction;
- request no new people unless explicit;
- use conservative camera/subject motion when fidelity matters;
- compare source and output at matching timestamps for video edits;
- reject morphing, face swaps, anatomy drift, duplicated limbs, sudden wardrobe changes, and inconsistent lighting.

Never claim identity continuity from a provider response alone.
