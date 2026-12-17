# Outcome Recipes

These recipes define order and proof, not fixed tool schemas. Discover every dynamic tool before use and let one CLI, Clippy workflow, MCP call, or Python recipe own each mutation.

## Review cut from a long video

1. Import/upload/register the intended source and wait for readiness.
2. Read audio health; retrieve or create a transcript.
3. Load creator preferences only when they affect the request.
4. Inspect transcript context and select a complete hook-to-payoff range.
5. Create candidate clips, then inspect their exact source bounds.
6. Create/select a project and sequence; assemble A-roll and re-read the timeline.
7. Apply destination framing, captions, and graphics.
8. Add only justified B-Roll or Alter work after plan, approval, and generation QA.
9. Analyze and polish audio.
10. Run delivery QA, render/export the current state, and inspect the artifact.

## Creator-style social package

1. Read the creator profile and learned preferences.
2. Separate explicit user direction from inferred preferences.
3. Build one shared visual direction for clip, captions, thumbnail, and B-Roll.
4. Prepare a thumbnail prompt and B-Roll plan before any generation.
5. Present concepts and a live capped estimate; generate approved assets only.
6. Apply assets to the intended clip-local ranges and inspect identity/crop/continuity.
7. Run delivery QA before social copy or scheduling.
8. Refresh exact social accounts and obtain separate publish/schedule approval.

For an enterprise package, verify the client's selection tick as deliverable status `selected` before any `social schedule` or publish operation. Only the workspace owner in the client portal, a delegated operator key once the owner enables delegated approval, or ClipIt support (audited) can set it; without that, wait and report `awaiting_client_selection`.

## B-Roll package

1. Read the target clip/transcript and identify the spoken moment needing proof, clarification, pacing, or emotional support.
2. Read the creator profile when brand context matters.
3. Plan a small set of concepts; label purpose and clip-local placement for each.
4. Choose `single_image`, `text_to_video`, `reference_to_video`, or `continue_video` (`start_end_frame` is deprecated and rejected; use `reference_to_video` with two `@ImageN` references for two-beat transitions).
5. Use Meta Muse Image 2 still intent (when generating a frame-1 still) and Meta Muse Video 2 prompting (`4–30s` at `720p`); use `planContinueVideo` / `generateContinueVideo` to extend an existing B-Roll clip.
6. Preflight and confirm the selected concept and cap.
7. Wait/resume the generation job; inspect sampled frames.
8. Apply the result to the exact clip-local range and re-read layers.
9. Confirm source audio remains authoritative and run timeline/delivery QA.

## Selected-section Alter

1. Read the current clip and normalize the selected clip-local range.
2. Analyze whether the request is one bounded visual delta and supported by the current tool.
3. Plan first; inspect preservation invariants and estimate.
4. Write a `4–30s` Meta Muse Video 2 V2V instruction ending “Keep everything else the same.” (note both input and output seconds are billed, and `preserveOriginalAudio` defaults to `true`).
5. Confirm the exact range, operation, and cap; generate once.
6. Wait/resume the same job and compare source/output at matching timestamps.
7. Apply only after QA passes; re-read the resulting layer and preserve source audio.
8. Revert rather than stacking compensating edits if the selected result is wrong.

## Voiceover package

1. Read current audio and target duration.
2. Finalize literal script and separate performance direction.
3. Plan voiceover; verify voice/language and live estimate.
4. Confirm generation and cap.
5. Inspect spoken words, pronunciation, pacing, and duration.
6. Apply as an explicit audio layer, then set placement, volume, fades, ducking, and source-audio behavior.
7. Listen to the final mix and run delivery QA.

## Music-bed package

1. Analyze existing dialogue, source audio, and edit energy.
2. Build an instrumental production brief unless vocals were explicit (`lyrics` are optional even for vocals on Lyria 4; omit to let the model write them). Any optional reference audio (`build_around` or `style_reference`) must be purely instrumental (no singing, speech, or humming).
3. Keep provider style/lyrics separate from placement, looping, fades, level, and ducking. Soft target duration is `45–300s` (shorter requests generate roughly `45s` and trim on the timeline).
4. Plan, preflight, confirm, and generate under the approved cap.
5. Inspect musical form, unrequested vocals, loop seam, and duration.
6. Apply at restrained level, duck under speech, and listen to the final mix.

## Blueprint-to-edit

1. Confirm the reference blueprint and target sources are authorized and inspectable.
2. Analyze structure, rhythm, graphics, effects, crop, audio, and platform intent without copying protected assets or identity.
3. Convert the analysis into an execution plan with asset mappings and explicit unsupported items.
4. Resolve target assets and audit rollout readiness.
5. Create durable job state; execute one pass at a time and checkpoint after each mutation.
6. Apply text/effect primitives only from approved target content.
7. Run blueprint comparison QA and normal delivery QA on the current result.

## Publish-ready handoff

1. Confirm the selected clip and current exact export.
2. Run delivery QA and resolve/waive every blocker.
3. Create/inspect the thumbnail package if required.
4. Read live social accounts and pin exact account IDs.
5. Draft platform-specific copy without changing facts or quotes.
6. Obtain approval for exact artifact, destination account, copy, timing, and cap.
7. Publish/schedule once; wait for per-platform result and return URLs/errors.

For enterprise, the client's selection tick (deliverable status `selected`) is REQUIRED before any `social schedule` or publish operation. Follow `enterprise-exactness.md`. Only the workspace owner in the client portal, a delegated operator key once the owner enables delegated approval, or ClipIt support (audited) can set the tick; without that, wait and report `awaiting_client_selection`. The operator must not select, unselect, or publish a merely ready item.
