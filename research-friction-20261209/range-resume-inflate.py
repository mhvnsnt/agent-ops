#!/usr/bin/env python3
"""range-resume-inflate.py — Tier0/1 resumable stream inflate (friction 2026-12-09, C).
Network disconnects never reset inflate state: on failure, re-issue
Range: bytes=<fed>- (+If-Range etag), verify 206 + Content-Range start,
keep feeding the SAME decompressobj. Every compressed chunk is tee'd to
<out>.part first, so process death resumes by re-inflating the local .part
(CPU only) then continuing the Range fetch — network progress is monotonic.
Usage: range-resume-inflate.py URL OUT [--gzip|--zlib|--raw]
       range-resume-inflate.py --self-test
"""
import hashlib, http.client, os, sys, time, urllib.request, zlib

CHUNK = 1 << 20

def fetch_range(url, offset, etag, timeout=60):
    req = urllib.request.Request(url, headers={
        "Range": f"bytes={offset}-", "User-Agent": "range-resume-inflate/1.0",
        **({"If-Range": etag} if etag else {})})
    resp = urllib.request.urlopen(req, timeout=timeout)
    if offset and resp.status != 206:
        raise IOError(f"server ignored Range (status {resp.status}); refusing to stitch")
    cr = resp.headers.get("Content-Range", "")
    if offset and not cr.startswith(f"bytes {offset}-"):
        raise IOError(f"Content-Range mismatch: {cr!r} for offset {offset}")
    return resp, resp.headers.get("ETag") or etag

def run(url, out, wbits, max_retries=50):
    part, fed, etag = out + ".part", 0, None
    dec = zlib.decompressobj(wbits)
    mode = "wb"
    if os.path.exists(part) and os.path.getsize(part):  # Tier1: rebuild state locally
        with open(part, "rb") as f:
            while (b := f.read(CHUNK)):
                dec.decompress(b); fed += len(b)
        print(f"resumed: re-inflated {fed} local bytes, fetching rest", file=sys.stderr)
    retries = 0
    with open(part, "ab") as pf, open(out, "ab" if fed else "wb") as of:
        if fed:  # rewrite output from .part to keep it consistent
            of.truncate(0); d2 = zlib.decompressobj(wbits)
            with open(part, "rb") as f:
                while (b := f.read(CHUNK)): of.write(d2.decompress(b))
            dec = d2
        while True:
            try:
                resp, etag = fetch_range(url, fed, etag)
                remaining = int(resp.headers.get("Content-Length") or -1)
                while True:
                    try: b = resp.read(CHUNK)
                    except http.client.IncompleteRead as e:
                        b = e.partial or b""  # salvage received bytes, then reconnect
                        if b:
                            pf.write(b); pf.flush(); os.fsync(pf.fileno())
                            of.write(dec.decompress(b)); fed += len(b)
                        raise ConnectionError(f"IncompleteRead salvaged {len(b)}B")
                    if not b:
                        if remaining > 0:  # read(amt) hides truncation; ledger catches it
                            raise ConnectionError(f"truncated body: {remaining}B short")
                        break
                    if remaining > 0: remaining -= len(b)
                    pf.write(b); pf.flush(); os.fsync(pf.fileno())
                    of.write(dec.decompress(b)); fed += len(b); retries = 0
                of.write(dec.flush()); return fed
            except (IOError, http.client.HTTPException, ConnectionError, TimeoutError) as e:
                retries += 1
                if retries > max_retries: raise
                wait = min(60, 2 ** retries)
                print(f"disconnect at fed={fed} ({e}); retry {retries} in {wait}s",
                      file=sys.stderr)
                time.sleep(wait)

def self_test():
    import gzip, random, tempfile, threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    payload = random.Random(7).randbytes(3_000_000)
    blob = gzip.compress(payload)
    state = {"drops_left": 2}
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            rng = self.headers.get("Range", "")
            start = int(rng.removeprefix("bytes=").rstrip("-")) if rng else 0
            body = blob[start:]
            self.send_response(206 if start else 200)
            self.send_header("Content-Range", f"bytes {start}-{len(blob)-1}/{len(blob)}")
            self.send_header("ETag", '"v1"'); self.send_header("Content-Length", len(body))
            self.end_headers()
            if state["drops_left"]:  # drop mid-body twice
                state["drops_left"] -= 1
                self.wfile.write(body[:len(body)//3]); self.connection.close(); return
            self.wfile.write(body)
    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "out.bin")
        fed = run(f"http://127.0.0.1:{srv.server_port}/f.gz", out, 31)
        got = open(out, "rb").read()
        assert got == payload, "payload mismatch"
        assert hashlib.sha256(got).digest() == hashlib.sha256(payload).digest()
        print(f"SELF-TEST PASS fed={fed} compressed={len(blob)} "
              f"out={len(got)} after 2 mid-body drops, no restart-from-zero")
    srv.shutdown(); return 0

if __name__ == "__main__":
    if "--self-test" in sys.argv: sys.exit(self_test())
    wbits = 31 if "--gzip" in sys.argv else (-15 if "--raw" in sys.argv else 15)
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    print(f"fed={run(pos[0], pos[1], wbits)}")
