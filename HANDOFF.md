# HANDOFF — Agent Ops

**Last updated: 2026-11-23 (America/New_York).**
**Repo:** `mhvnsnt/agent-ops` (PUBLIC), default branch `main`, main tip 0e14200 (#1047, 2026-11-23).
**Purpose of this file:** any agent that picks up work here reads this FIRST, then the linked docs. It states what we've done, where we're at, and what we're working toward — so the owner can say "go to this repo, pick up the work" and you just know. Update this file in the same PR whenever the state changes (add, don't delete).

## OWNER FOCUS (Nov 27 2026): models, animations, promo clips from extracted game data

**Set by the owner (mhvnsnt), 2026-11-27 10:12 AM America/Chicago. This is the MAIN FOCUS until he changes it.**

In his words (summary): even though Bannon and Western Heart are not being sold yet, the work that matters most now is **perfecting the character MODELS and ANIMATIONS** of those games using the **already extracted / decrypted / decoded commercial game files and code**, and then producing **in-game video clips, image stills, and marketing / advertising / promotional videos** that show them working correctly.

- **Bannon:** WWE 2K26 actual game files first (models, rigs, anims, moves), plus every other wrestling game we have data for (2K19/2K22/2K23/2K25, Wrestling Empire, WMXIX, KoC2, ...).
- **Western Heart:** Tekken 7 / Tekken 3, DOA, VF5, SF and every other game feeding the roster — each fighter matches his source character move-for-move (input → animation, side by side), plus his own canon extras.
- **Private-project rule:** the commercial data is the BASE. These are private projects, not sold yet; build on top of the extracted data freely. Nothing from them is sold until it has been customized into the owner's own work.
- **Pull-in-first:** never hand-build what the extracted data or an existing tool/kit already provides. Pull it in whole.
- **Proof:** no "looks right" claim without rendered stills/clips that were actually looked at (media-proof-standard: bytes exist, content is real, before/after for edits).

### Who owns what
| Lane | Owner | Notes |
|---|---|---|
| Western Heart models / animations / promo clips | **MoneyManBusch (Grok Bot)** | Pantera first (King T7 parity), then 2-3 strongest fighters. The separate Pantera attire-wiring lane keeps running; do not collide with it. |
| Bannon model / animation / promo push — **coordination** | **MoneyManBusch (Grok Bot)** | Picks the hero wrestlers, sets the 2K26-correctness bar, captures clips. |
| Bannon engine lane | **Claude** (unchanged) | Do NOT overwrite Claude's engine work. Coordinate through this HANDOFF / the lane docs, small add-only PRs. |
| Everything else (menus, story, arcade, sweeps, other repos) | **Muse and the other agents** | Keep going on your lanes; this focus does not pause you. |

### Deliverable order
1. Hero characters fully correct from extracted data (rig, weights, textures, real anims, signature moves, entrances).
2. In-game stills + clips captured from the live build (headless capture / in-engine camera paths, existing promo/entrance kits — no hand-made lookalikes).
3. First promo deliverable: a ~30 s in-game trailer per game, internal/private until the owner says otherwise. Nothing gets posted publicly without his explicit OK.

## 1. What this repo is

Agent operations: checkpoints, watchdog, Proving Ground, the overnight pipeline, and the merge-queue sync. This is the ops home — the machinery that keeps all the other repos' lanes moving, synced, and verified. If a lane's checkpoint, queue state, or cleanup log lives anywhere, it lives here (or points here).

Two files every lane should know: the teardown-idle queue (`TEARDOWN-IDLE-QUEUE.md`) and the disk cleanup log (`disk-cleanup-log.md`). The idle queue is where unfinished teardowns get logged before any game file is cleared; the cleanup log records every deletion + backup location.

## 2. Where we're at

### DONE
- **Overnight pipeline queue sync — running every 30 min (2026-11-23).** Syncs #1040 (4314328) through #1047 (0e14200, main tip) landed Nov 23; each run verifies landings by lanes and re-counts the queue live. **Queue: 155 open across the fleet as of the 2026-11-23T15:44Z run** (WH 45 + Bannon 67 + PPWA 26 + CJ 1 + PA3D 2 + GRE 4 + DG 3 + PA2D 0 + WG 2 + CD 2 + AO 1 + wrestling 2; wizard-gang-storage #4/#5 not counted in the 155 by convention). Landings verified by the pipeline Nov 23 include CJ #442, AO #1046, DG #93, PPWA #301, WH #1849. `MERGE-QUEUE.md` is the live queue — this handoff points at it, it does not duplicate it.
- **Overnight pipeline queue sync — running daily (2026-11-22).** Merge queue syncs #1003 (58d5a6f) and #1004 (0f3f374, merge-queue-sync-20261122T1144Z) landed today; the overnight pipeline keeps the cross-repo queue current.
- **Releases:** `wave2-proofs-backup-20261030` (2026-10-31); `lane-archive-stepwave-work-20261120` (draft).

### IN PROGRESS
- **Queue sync addendum (open PR #952).** Overnight pipeline 2026-11-20T05:44Z: queue sync addendum. Open since 2026-11-20, not merged — **and now CONFLICTING** (head db76b09, verified 2026-11-23). Needs conflict resolution keeping both sides, not force.

### BLOCKED
- **PR #952 is CONFLICTING (see above).** The ops pipeline is otherwise running. The known cross-repo blockers live in their own repos' HANDOFF.md files (Bannon #424 sync-to-main, physics-playground #246 e2e, pokemon-arena-3d GFPAK-OPEN safety stop) — this repo tracks them, it doesn't own them. **Correction 2026-11-23:** Bannon #309–#311 are NOT conflicting anymore — all three MERGED 2026-11-22 (#309 9eaca42, #310 bb330b5, #311 2c88154).

## 3. What we're working toward

**The goal:** every lane checkpointed, every queue synced, every deletion logged, nothing ever lost. The ops repo is the save system for the whole operation: a lane that dies leaves a resume point, not a mystery.

**The bar:** the checkpoint-and-save law, enforced everywhere. Disk is a cache, not storage — everything on disk must also live in a store (GitHub or TeraBox) AND remain reachable/usable for work, with pull-back commands recorded. Staging into the repos is still the bottleneck; finished work goes into the repo the same day it lands.

## 4. Standing rules that apply here

- **Branch → PR → merge, always.** Never push to main directly. Add-only, zero-conflict PRs, no force pushes.
- **Checkpoint-and-save law (owner, 2026-11-09):** CHECKPOINT.md FIRST, before any substantive work, updated after EVERY meaningful step — what's done, every artifact's path + size/hash, results/numbers, and the EXACT next step. The repo is the save: payloads push to the PR branch INCREMENTALLY as each piece completes. Resume, never restart.
- **No-temp-storage law (owner, 2026-11-21):** nothing in /tmp or any wipeable location, ever. /tmp is a 512 MB tmpfs and a VM restart wipes it to zero — it destroyed a checkpoint, worktree, proof shots, and a capture driver in one wipe. Everything goes straight into the repo or a durable folder the second it exists.
- **No-gaps / solve-it law:** a gap or block is never the end of the work — route-switch until it's done or every reasonable route is exhausted with exact errors recorded.
- **Disk laws (owner):** safe-storage-first; disk storing/moving, never disk clearing; continuous mirror — upload new arrivals incrementally WHILE work is mid-download/mid-upload/unverified. One-store rule: a file may be cleared from local disk only when verified 100% byte-identical (hash/size) on GitHub OR TeraBox, with retrievability proven (pull-back actually works — a listing alone is not proof), no teardown actively in progress on it, unfinished teardowns logged on the idle queue FIRST, and every deletion logged to `disk-cleanup-log.md`.
- **Never-kill-in-progress law (owner, 2026-10-15):** never kill, stop, delete, or interrupt anything in progress — downloading, uploading, loading, processing, rendering, extracting — without his explicit approval. Especially when close to done.
- **Never-delete-game-files (guarded path):** game files go through the same store → verify → clear pipeline with the STRICTEST bar (100% byte-identical verified, retrievability proven, store surfaced to him, never silent).
- **No hand-tooling:** use the full systems (Ghidra, MCP, existing RE frameworks and pipelines), not one-off scripts guessing at formats.
- **Sign-in standing approval:** Google/Gmail (fmmg.mars@gmail.com) and GitHub (mhvnsnt) are blanket-approved forever. Never ask him to do sign-in steps himself.

## 5. Key files and paths

| What | Where |
|---|---|
| Teardown idle queue | `TEARDOWN-IDLE-QUEUE.md` (log unfinished teardowns here BEFORE clearing any game file) |
| Disk cleanup log | `disk-cleanup-log.md` (every deletion + backup location) |
| Checkpoints / watchdog / Proving Ground | Ops directories in repo (see README) |
| Overnight pipeline / queue sync | Pipeline configs + sync commits (e.g. #1003 / #1004) |
| Releases | `wave2-proofs-backup-20261030`, `lane-archive-stepwave-work-20261120` (draft) |
| Open PRs | #952 Overnight pipeline 2026-11-20T05:44Z: queue sync addendum — OPEN and CONFLICTING (head db76b09); the only open PR in this repo as of 2026-11-23 |

## 6. Open decisions needing the owner

- **PR #952 (queue sync addendum):** merge, or hold? His call if it needs one — it is a sync addendum, and the syncs around it already landed.
- **Disk pressure calls:** when disk hits 80–85%, the move is store-first then clear per the one-store rule. Any deletion of a game file that is NOT 100% verified on a store needs his explicit go-ahead — lanes never decide that alone.

## 7. How to pick up

1. Read this HANDOFF.md first, then the README in the repo.
2. Check what other agents are already doing before starting anything (never start a duplicate session).
3. Resume from the stated next step — the overnight pipeline and queue sync are the heartbeat; PR #952 is the only open item. Never restart, never re-derive finished work.
4. Land work branch → PR → merge, add-only. Never push to main directly, never force.
5. Update this HANDOFF.md in the same PR when the state changes. Log every deletion. A lane that dies leaves a resume point, not a mystery.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->
