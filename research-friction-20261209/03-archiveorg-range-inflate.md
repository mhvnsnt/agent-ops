# Friction 2026-12-09 C — archive.org range-fetch restarts (55.5 GB inflate)
[[RESEARCH-PULLIN-INDEX]]

Evidence: at-inflate2.py streaming 55.5GB from archive.org; proxy disconnect +
IncompleteRead Dec 9; relaunched from scratch (PID 2822→4250), 1–8GB per attempt.
Oct-19 covered aria2/curl whole-file resume, NOT mid-deflate inflate.

## Verified answer
Mid-deflate resume from arbitrary offset: **impossible** — Huffman/bit state isn't
serializable; Python has no inflatePrime, decompressobj.copy() is in-memory only.
Resume exists only at deflate block boundaries with checkpointed {compressed
offset, bit position, uncompressed offset, preceding 32KiB window} (zlib zran.c).
https://raw.githubusercontent.com/madler/zlib/develop/examples/zran.c
Key corollary: a disconnect does NOT destroy inflate state unless the process
dies — restart-from-scratch is a design choice. Range resume must verify 206 +
Content-Range start (+If-Range etag) before feeding the decoder.

## Candidates
| Candidate | License | Verdict |
|---|---|---|
| Tier0 same-process Range retry (own glue) | — | ✅ PULL IN — wired below |
| gztool (zran index, interruptible) | zlib | 📄 pull when random access/re-extract needed |
| indexed_gzip | zlib | 📄 Python alt; needs seekable local file |
| rapidgzip | MIT OR Apache-2.0 | 📄 optional local-inflate speed |
| aria2 -c / curl -C - download-first | decided Oct-19 | ✅ durable default when disk allows |
| pugz | MIT | ❌ prototype, ASCII-only |
| zindex/libznz | unverified | ❌ superseded |
| zstd seekable | BSD-3/GPLv2 | ❌ this lane (already deflate); adopt for OUR archives |

archive.org: no published numeric download rate limit found in official help
(don't cite Wayback CDX limits); IA promotes BitTorrent for large items
(piece-checking = inherently resumable — check item torrent). Etiquette:
1–2 connections, backoff honoring Retry-After, checksum vs item metadata.

## Wired: `range-resume-inflate.py` (this dir, self-test PASS)
Tier0+1: tee compressed chunks to `<out>.part` (fsync) before inflating; on
disconnect salvage IncompleteRead.partial, ledger-check truncation (read(amt)
hides it — bug found by self-test, fixed), re-Range from bytes-fed with
If-Range, verify 206/Content-Range, same decompressobj. Process death:
re-inflate local .part (CPU only) then continue fetch — network monotonic.
Self-test: local Range server drops mid-body twice → 3,000,000 B payload
byte-identical, fed=3,000,938, zero restart-from-zero.
Queued: gigaleak lane adopts Tier0 patch or aria2 download-first; NOT applied
here (live lane untouched).
