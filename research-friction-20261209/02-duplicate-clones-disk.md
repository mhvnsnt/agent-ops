# Friction 2026-12-09 B — duplicate full clones pin disk at 76%
[[RESEARCH-PULLIN-INDEX]]

Evidence: disk 114G/150G (76%) for days; ~15 duplicate full workdirs 2.2–5.0G
(pokemon-arena-3d merge lanes etc.); guardian clears 0 — git-dirty / unstored
diffs / no manifest. Nov-24 covered manifest-gen; Nov-27 recommended
worktree+partial-clone as conventions — NOT adopted, duplicates keep landing.

## Verified mechanics
- `git worktree`: one object store/refs, per-lane HEAD/index/dirty. Kills duplicate
  `.git/objects`, NOT duplicate checkouts. https://git-scm.com/docs/git-worktree.html
- Local-path clone hardlinks objects (safe, inode refcount); URL clone copies all.
  https://git-scm.com/docs/git-clone/2.47.0.html
- `--shared`/`--reference` alternates: borrower "starts out without any object of
  its own"; donor prune/delete → borrower corrupt. **BAN in lane briefs** — invisible
  dependency defeats ONE-STORE/guardian. `--dissociate` safe, saves nothing.
- Partial clone blob:none shrinks history, checkout unchanged, promisor=network dep.
  Sparse-checkout is the only checkout shrinker (EXPERIMENTAL upstream).
- gc/repack: within-repo only, zero cross-clone dedupe.

## Candidates
| Candidate | License | Verdict |
|---|---|---|
| git worktree (built-in) | GPL-2.0 | ✅ PULL IN — primary fix for new lanes |
| Local-path hardlink clone | GPL-2.0 | ✅ interim where worktree blocked |
| Bare central + worktrees | GPL-2.0 | 📄 pilot |
| Sparse-checkout cone / blob:none | GPL-2.0 | 📄 conditional per lane |
| --shared/--reference | GPL-2.0 | ❌ BAN (data-loss trap above) |
| scalar | GPL-2.0 | ❌ skip (layout+maintenance fights guardian) |
| jdupes / rdfind checkout dedupe | MIT / GPLv2+ | ❌ skip — hardlinked checkout = cross-lane write-through |

## Wired: `dup-clone-audit.py` (this dir, read-only, tested)
Groups repos by normalized origin, splits objects vs total bytes (hardlink-aware),
flags dirty/unpushed/alternates, shared worktrees excluded from waste, prints
duplicate-store count + objects-reclaimable upper bound. Deletes/fetches/writes
nothing (`GIT_OPTIONAL_LOCKS=0`). Scratch test (2 clones + 1 worktree, same
remote): correctly 1 duplicate store, 208,896 B reclaimable upper bound
(first version triple-counted shared worktree objects — found+fixed by test).
Queued: run bounded over ~/workspace top-level lane dirs, publish objects/checkout
split for pokemon-arena-3d group; adopt lane rule: "One clone per remote; new
lane = `git worktree add`; never fresh URL clone, never --shared; end with push +
`git worktree remove` (dirty refusal is the gate working)."
