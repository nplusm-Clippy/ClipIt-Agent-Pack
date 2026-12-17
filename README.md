# ClipIt Agent Pack

ClipIt Agent Pack equips a shell- or MCP-capable agent to act as a practical video editor: ingest footage, understand transcripts, shape a story, assemble timelines, frame subjects, caption, generate supporting media, mix audio, render, deliver, publish, and prove the result is ready.

Pack version `3.2.0` is described by [`agent-pack.manifest.json`](agent-pack.manifest.json). It uses media prompting contract `media-prompting-contract.v3` (Meta Muse Image 2, Meta Muse Video 2 across all 5 endpoints, Google Lyria 4, and Gemini 3.8 Flash TTS), retains capability contract `clipit-agent-capabilities.v1`, requires ClipIt CLI `0.3.1` or newer when using the CLI transport, and keeps `clipit-operator` active for every ClipIt task. The optional native Hermes plugin uses the additive platform contract `2026-09-16`. Hosted MCP, REST, CLI, and Python workflows all run independently of Hermes.

Version 3.1 adds the optional native Hermes Control Room with Activity, Outputs, named sources, exact approvals, operation recovery and diagnostics. The [generated capability inventory](docs/capability-inventory.json) records all 18 skills and 52 executable scripts plus eight support modules. See [native installation and operations](docs/hermes-plugin.md) and [shared platform contract](docs/platform-client.md). Real-media acceptance, accessibility and extended mixed-client testing remain separate from the recorded model-free checks.

## Connect ClipIt

Install the current CLI and use browser-linked login:

```bash
npm install -g @clipit-ai/cli@latest
clipit login
clipit doctor --json
clipit auth status --json
```

Use `clipit login --no-browser` in a headless terminal. For CI or a manually issued key, pass the secret only through hidden standard input:

```bash
printf '%s' "$CLIPPER_API_KEY" | clipit auth set-key --stdin
```

Never put a key in a prompt, skill file, repository, command-line argument, or log.

Install ClipIt's live credential-free CLI instructions for the host agent:

```bash
clipit agent install codex       # or claude, hermes, openclaw, generic, or another name
clipit agent doctor codex --json
clipit agent update codex
```

The CLI-generated instruction is the live connection layer. This repository adds the deeper editor/creator skill pack and Python REST/enterprise fallbacks.

### ThinkOS

Choose **ThinkOS** on [ClipIt's Agents page](https://clipit.dev/agents) for a tailored, keyless setup prompt. Copy the newly issued key separately into ThinkOS's protected form when its agent opens it; never paste the key into chat. ThinkOS can launch the existing local CLI bridge through its protected MCP host, even when the agent has no general shell. Follow the [ThinkOS host guide](docs/thinkos.md) for account setup, secret binding, tool verification, and the tools-only resource limitation. CLI `0.3.1` is the minimum CLI version; the Agent Pack's `3.2.0` is a separate release version.

## Install the Full Pack

### Hermes native plugin and Control Room

Use the [v3.2.0 release](https://github.com/nplusm-Clippy/ClipIt-Agent-Pack/releases/tag/v3.2.0). Resolve that release tag to an exact commit, then install with Python tools initially disabled:

```bash
CLIPIT_RELEASE_SHA="$(git ls-remote --tags https://github.com/nplusm-Clippy/ClipIt-Agent-Pack.git \
  'refs/tags/v3.2.0' 'refs/tags/v3.2.0^{}' | awk 'NR == 1 { sha = $1 } /\^\{\}$/ { sha = $1 } END { print sha }')"
test "${#CLIPIT_RELEASE_SHA}" -eq 40 && \
  hermes plugins install nplusm-Clippy/ClipIt-Agent-Pack --ref "$CLIPIT_RELEASE_SHA" --no-enable
```

Review Hermes' scan findings and enter the ClipIt key only in its hidden prompt. Follow the [dependency, profile and separate Desktop enablement steps](docs/hermes-plugin.md#install-version-320) before enabling tools. The native package already includes all 18 skills; a separate portable install is unnecessary. The release record includes the exact source commit and archive checksum.

### Codex or another AGENTS.md agent

Clone the repository and work from its root. The agent reads [`AGENTS.md`](AGENTS.md), keeps [`clipper/clipit-operator/SKILL.md`](clipper/clipit-operator/SKILL.md) active, and loads the smallest domain skill needed for each task.

### Claude Code

Clone the repository and work from its root. [`CLAUDE.md`](CLAUDE.md) routes Claude to the same operating and domain skills.

### Portable / legacy Hermes skills

The generated [`skills/`](skills/manifest.json) bundles work without the native plugin. Each includes its referenced documents and Python fallbacks, with source hashes. The canonical authored skills remain in `clipper/`; other harnesses can copy a generated skill directory to their normal skill location without cloning the repository.

Hermes installs one full repository/skill identifier per command:

```bash
hermes skills tap add nplusm-Clippy/ClipIt-Agent-Pack

for skill in \
  clipit-operator video-management clip-creation timeline-editing \
  project-sequence-management creator-style crop-reframing caption-generation \
  thumbnail-generation broll-generation scene-alter audio-production \
  blueprint-to-edit delivery-qa export-rendering social-publishing \
  account-insights machine-payments; do
  hermes skills install "nplusm-Clippy/ClipIt-Agent-Pack/skills/$skill" || break
done
```

The portable commands read the repository's default branch and record its fetched revision; they are not pinned to the native release tag. For an immutable skill-only install, download the ZIP and SHA256 manifest from the versioned release, verify the archive, and copy only the chosen complete `clipit/skills/<skill>` directories into your harness's skill directory. For development, build and check bundles with `python3 tooling/build_portable_skills.py` and `python3 tooling/build_portable_skills.py --check`. Do not replace an installed skill without reviewing that user's changes.

`clipit-operator` is required. The remaining skills are installable domain modules; install the complete set for a general-purpose ClipIt editor. Run bundled Python commands from the installed skill directory, or use the script's absolute path, and install that bundle's `requirements.txt` in your chosen Python environment. CLI profiles and credentials work exactly as before; Hermes is optional.

## How an Agent Uses ClipIt

The authenticated server is the source of truth. Discover the live surface before guessing a tool or field:

```bash
clipit skills list --json
clipit skills describe <capabilityId> --json
clipit skills manifest --json
clipit media-guides list --json
clipit media-guides describe <guideId> --json
clipit tools list --json
clipit tools describe <functionName> --json
clipit context show --json
```

Use one execution owner per mutation, in this order:

1. A friendly `clipit <domain> <action>` command when it exactly covers the operation.
2. `clipit ask` for a multi-tool Clippy outcome.
3. `clipit run <functionName> --params @params.json` after live tool discovery.
4. The same discovered tools through the `clipit mcp stdio` bridge.
5. A script in `scripts/` only when CLI/MCP cannot express the operation or the enterprise exact contract requires it.

Do not replay the same uncertain mutation through another transport.

### Clippy workflows

```bash
clipit context use --video-id <videoId>
clipit ask "Find the strongest clip and prepare a review cut" --stream
```

If a workflow pauses, keep its job/conversation/approval IDs and use the exact printed approval or resume command:

```bash
clipit workflow status <jobId> --json
clipit workflow approve <jobId> --approval-id <approvalId> --decision approved
clipit workflow wait <jobId> --stream
```

### MCP (Hosted HTTP or local CLI bridge)

For the fastest, CLI-free setup across any MCP client (Claude Code, Codex, Antigravity, ThinkOS, OpenClaw, or custom agents), connect directly to ClipIt's **Hosted Streamable-HTTP MCP** endpoint from [ClipIt's Agents page](https://clipit.dev/agents):

- Endpoint: `https://clipit.dev/api/v1/mcp` (pass `Authorization: Bearer <CLIPPER_API_KEY>` in the host's secret config; never paste keys into chat or files).
- Hosted MCP serves live tool schemas, pricing, skills, and media guides directly from the ClipIt server whenever the platform updates.

Alternatively, configure a local MCP client to launch the CLI stdio bridge:

```bash
clipit mcp stdio
```

The bridge uses the active CLI profile and exposes live ClipIt tools plus progressive resources through `resources/list` and `resources/read`:

- `clipit://instructions`
- `clipit://manifest`
- `clipit://skills/<capabilityId>`
- `clipit://media-guides/<guideId>`

Read the manifest first, then only the skill and media-guide resources needed for the current editing pass. Paid generation, publishing, deletion, and other gated mutations return `requiresConfirmation`; retry the same tool with `confirmed: true` only after the user approves the exact operation and cap.

### Python REST fallback

Clip creation and rendering require ClipIt CLI >=0.3.1. The frozen `create_clip.py` and `render_clip.py` scripts omit `X-Idempotency-Key`, now required by `POST /api/v1/clips` and `POST /api/v1/clips/:id/render`, and will fail with `PROCESSING_IDEMPOTENCY_KEY_REQUIRED`. Use `clipit clips create` / `clipit clips render`; retain the echoed `idempotencyKey` and pass `--idempotency-key <the echoed key>` for exact retries. In `3.2.0`, `generate_broll.py` and `generate_thumbnail.py` were updated to match the current Meta Muse Video 2 and Meta Muse Image 2 REST schemas.

```bash
python3 -m pip install -r requirements.txt
python3 scripts/get_agent_instructions.py --target generic --format markdown
python3 scripts/list_videos.py
```

Every script supports `--help`. The scripts share CLI profiles and are not a second orchestration owner.

## Editorial Operating Model

The pack teaches agents to work in passes:

1. Ingest and source integrity.
2. Transcript/story paper edit.
3. A-roll assembly and pacing.
4. Format, crop, and visual context.
5. Captions and graphics.
6. B-Roll or selected-section Alter.
7. Dialogue, voiceover, music, and mix.
8. Whole-program delivery QA, then render/export/delivery/publish.

See the shared [editorial workflow](clipper/clipit-operator/references/editorial-workflow.md), [time/state model](clipper/clipit-operator/references/time-and-state.md), [outcome recipes](clipper/clipit-operator/references/outcome-recipes.md), and [media QA contract](clipper/clipit-operator/references/media-qa.md).

## Current Media Prompt Contracts

ClipIt selects and operates providers. Agents express typed intent through live ClipIt schemas and use the shared [media prompting contract](clipper/clipit-operator/references/media-prompting.md):

| Purpose | Current model route | Core prompt behavior |
| --- | --- | --- |
| Thumbnail and B-Roll still (create) | `meta/muse-image-2` on fal | Flat-rate single tier, arbitrary `W:H` (`1:4`–`4:1`), explicit exact text, crop-safe composition, invariants |
| Thumbnail and still edit | `meta/muse-image-2/edit` on fal | Up to 10 native `@ImageN` references, single-delta edit, `preserveInputDimensions` when locking size |
| B-Roll text-to-video | `meta/muse-video-2/text-to-video` on fal | `4–30s` at `720p` (no still fee), silent by default, optional `includeAudio` at same per-second rate |
| B-Roll image-to-video | `meta/muse-video-2/image-to-video` on fal | Locks frame 1 (`4–30s`, `720p`), motion-first, 9,964-char hard cap (`start_end_frame` is deprecated) |
| B-Roll reference-to-video & default lip-sync | `meta/muse-video-2/reference-to-video` on fal | Up to 20 `@ImageN` + 5 `@AudioN` (`<= 30s`), no `@VideoN`; `copy_exact` ends with `Copy the audio from @Audio1 as is.` |
| Video continuation / extend | `meta/muse-video-2/continue-video` on fal | `4–30s` new footage + `4–30s` context window (default `8s`, both billed); `seamless` or `hard_cut`; returns new clip only unless stitched; no `copy_exact` |
| Selected-section / standalone Alter | `meta/muse-video-2/video-to-video` on fal | `4–30s` at `720p`, `@Video1` + optional extra refs, input + output billed, `preserveOriginalAudio` default `true`, ends “Keep everything else the same.” |
| External-master lip-sync fallback | `minimax/h3-max/lip-sync/image-to-video` on fal | Narrow fallback **only** for continuous `> 6s` takes locked verbatim to an unedited external master audio file |
| Voiceover | `google/gemini-3.8-flash-tts` on Replicate | Literal spoken words separate from performance direction and voice/language controls |
| Music | `google/lyria-4` on Replicate | Flat-rate per track, `45–300s` soft target (`< 45s` trims on timeline), optional lyrics, instrumental-only reference audio |

Do not use older model attributions or a remembered provider price. Run a current plan/preflight for the exact request.

## Skills

| Skill | Purpose |
| --- | --- |
| [clipit-operator](clipper/clipit-operator/SKILL.md) | Always-on CLI/MCP, context, approval, spend, resume, state, and verification rules |
| [video-management](clipper/video-management/SKILL.md) | Ingest, assets, source registration, readiness, transcription, safe removal |
| [clip-creation](clipper/clip-creation/SKILL.md) | Transcript-grounded suggestions, manual clips, saved-clip lifecycle, exact enterprise recipe |
| [timeline-editing](clipper/timeline-editing/SKILL.md) | Inspect, add, move, trim, split, and remove timeline placements |
| [project-sequence-management](clipper/project-sequence-management/SKILL.md) | Organize projects, sequences, tracks, and alternate versions |
| [creator-style](clipper/creator-style/SKILL.md) | Read/infer/update/apply creator and learned preferences |
| [crop-reframing](clipper/crop-reframing/SKILL.md) | Subject/context detection, aspect conversion, timed/stacked layouts |
| [caption-generation](clipper/caption-generation/SKILL.md) | Word-timed captions, presets, exact canonical styles |
| [thumbnail-generation](clipper/thumbnail-generation/SKILL.md) | Meta Muse Image 2 thumbnail create/edit, `@ImageN` references, and image QA |
| [broll-generation](clipper/broll-generation/SKILL.md) | Meta Muse Video 2 B-Roll (I2V, T2V, R2V, continue-video) plan/generate/apply/QA |
| [scene-alter](clipper/scene-alter/SKILL.md) | Meta Muse Video 2 V2V selected-section/standalone visual Alter and revert |
| [audio-production](clipper/audio-production/SKILL.md) | Gemini 3.8 Flash TTS, Google Lyria 4 music, source audio, layers, and mix QA |
| [blueprint-to-edit](clipper/blueprint-to-edit/SKILL.md) | Parse and execute long edit blueprints with durable checkpoints |
| [delivery-qa](clipper/delivery-qa/SKILL.md) | Current-artifact visual/audio/technical/authority completion gate |
| [export-rendering](clipper/export-rendering/SKILL.md) | Current-state render/export, resume, download, enterprise delivery |
| [social-publishing](clipper/social-publishing/SKILL.md) | Exact artifact/account publishing, scheduling, and status |
| [account-insights](clipper/account-insights/SKILL.md) | Live estimates/caps, usage, balance, and analytics |
| [machine-payments](clipper/machine-payments/SKILL.md) | Explicitly approved live-catalog credit top-ups |

## Approval, Spend, and Async Safety

- Inspect/plan first. Paid generation, render/export, publish/schedule, payment, deletion, and irreversible state changes require the reported confirmation gate.
- Use `--max-credits <approved-cap>` and a current estimate; do not copy example prices.
- Store returned job, workflow, approval, plan, resume, and artifact IDs. Query status before retrying.
- Generic jobs use `clipit jobs wait`; exports use `clipit exports wait`; workflows use `clipit workflow wait`.
- Provider completion is not application, QA, export, delivery, client selection, or publishing.

## Enterprise Workspace Exactness

Enterprise workspace keys are ClipIt-team authority, not a normal-user feature. Use one non-default named profile per workspace and verify the exact workspace before any client read or mutation:

```bash
clipit auth set-key --stdin --profile "enterprise-client-slug"
clipit auth use "enterprise-client-slug"
python3 scripts/verify_enterprise_workspace.py \
  --workspace-id "<expected-workspace-id>" \
  --profile "enterprise-client-slug"
```

Use Source Library registration, canonical snapshot identity, the complete approved caption object/hash, a read-only exact-delivery plan, the same capped confirmed request through resume, and an exact-lineage ready deliverable. Only the workspace owner in the client portal, a delegated operator key once the owner enables delegated approval, or ClipIt support (audited) may select it. Direct captioned legacy enterprise rendering and publishing a merely ready delivery are blocked.

The complete authority-preserving sequence and recovery rules are in [enterprise-exactness.md](clipper/clipit-operator/references/enterprise-exactness.md). Existing Python contract scripts and tests remain the executable source of truth.

## Development Validation

```bash
python3 -m unittest discover -s tests -v
python3 tooling/build_portable_skills.py --check
python3 tooling/build_parity_inventory.py --check
```

The test suite validates existing enterprise authority contracts, skill/manifest parity, reference packaging, current media terminology, and public B-Roll/thumbnail request shapes.

## License

MIT
