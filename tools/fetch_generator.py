"""Download only the synthesis weights of a remote Coqui VITS checkpoint.

A .pth file is a zip archive, and training checkpoints are mostly optimiser and discriminator state.
Range requests fetch just the tensors needed to speak (about a tenth of the file).
The pickle inside is read with an allow-list, so nothing in it can run code.

    python tools/fetch_generator.py SYSPIN/vits_Hindi_Female build/syspin_hi_female
"""
import collections
import io
import json
import pickle
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np

PARTS = ("text_encoder.", "duration_predictor.", "flow.", "waveform_decoder.")
DTYPES = {"FloatStorage": "<f4", "HalfStorage": "<f2", "LongStorage": "<i8", "DoubleStorage": "<f8", "IntStorage": "<i4",
          "BoolStorage": "?", "ByteStorage": "u1"}
CHUNK = 4 << 20


class Remote(io.RawIOBase):
    """Seekable read-only view of a URL."""

    def __init__(self, url: str):
        self.http = httpx.Client(follow_redirects=True, timeout=60, transport=httpx.HTTPTransport(retries=5))
        self.url, self.pos = url, 0
        r = self.http.get(url, headers={"Range": "bytes=0-0"})
        r.raise_for_status()
        self.size = int(r.headers["content-range"].rsplit("/", 1)[1])

    def fetch(self, start: int, end: int) -> bytes:
        for attempt in range(6):
            try:
                r = self.http.get(self.url, headers={"Range": f"bytes={start}-{end - 1}"})
                r.raise_for_status()
                if len(r.content) == end - start:
                    return r.content
            except httpx.HTTPError as e:
                if attempt == 5:
                    raise
                print("  retry:", type(e).__name__, flush=True)
        raise OSError(f"short read at {start}")

    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = off + (0, self.pos, self.size)[whence]
        return self.pos

    def readinto(self, buf):
        end = min(self.size, self.pos + len(buf))
        data = self.fetch(self.pos, end) if end > self.pos else b""
        buf[:len(data)] = data
        self.pos += len(data)
        return len(data)


class Lazy:
    def __init__(self, storage, offset, size, stride, *_):
        self.key, self.dtype = storage
        self.offset, self.size, self.stride = offset, size, stride


class Ignored:
    """Stands in for every class that is not needed."""

    def __init__(self, *a, **k): pass
    def __call__(self, *a, **k): return Ignored()
    def __setstate__(self, s): pass
    def __setitem__(self, k, v): pass
    def append(self, v): pass
    def extend(self, v): pass


class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ("collections", "OrderedDict"):
            return collections.OrderedDict
        if (module, name) == ("torch._utils", "_rebuild_tensor_v2"):
            return Lazy
        if module == "torch" and name in DTYPES:
            return type(name, (), {"dtype": DTYPES[name]})
        return Ignored

    def persistent_load(self, pid):
        return pid[2], getattr(pid[1], "dtype", None)


def main(repo: str, out: str) -> None:
    dest = Path(out)
    dest.mkdir(parents=True, exist_ok=True)
    base = f"https://huggingface.co/{repo}/resolve/main/"
    cfg = httpx.get(base + "config.json", follow_redirects=True, timeout=60)
    cfg.raise_for_status()
    json.loads(cfg.text)
    (dest / "config.json").write_text(cfg.text, encoding="utf8")

    remote = Remote(base + "best_model.pth")
    zf = zipfile.ZipFile(io.BufferedReader(remote, 1 << 18))
    names = {n.split("/", 1)[1]: zf.getinfo(n) for n in zf.namelist()}
    state = SafeUnpickler(io.BytesIO(zf.read(names["data.pkl"]))).load()["model"]
    want = {k: v for k, v in state.items() if k.startswith(PARTS) and isinstance(v, Lazy)}

    infos = {v.key: names[f"data/{v.key}"] for v in want.values()}
    assert all(i.compress_type == zipfile.ZIP_STORED for i in infos.values())
    # merge neighbouring tensors into ranges, then cut the ranges into chunks
    ranges = []
    for i in sorted(infos.values(), key=lambda i: i.header_offset):
        start, end = i.header_offset, i.header_offset + i.file_size + 1024
        if ranges and start - ranges[-1][1] < 1 << 18:
            ranges[-1][1] = max(end, ranges[-1][1])
        else:
            ranges.append([start, end])
    jobs = [(s, min(s + CHUNK, e, remote.size)) for a, e in ranges for s in range(a, e, CHUNK)]
    print(f"{repo}: {sum(e - s for s, e in jobs) >> 20} MB of {remote.size >> 20} MB, {len(want)} tensors", flush=True)
    done = {}
    with ThreadPoolExecutor(8) as pool:
        for n, (job, data) in enumerate(zip(jobs, pool.map(lambda j: remote.fetch(*j), jobs)), 1):
            done[job[0]] = data
            if n % 5 == 0 or n == len(jobs):
                print(f"  {n}/{len(jobs)}", flush=True)
    blobs = [(a, b"".join(done[s] for s in range(a, e, CHUNK))) for a, e in ranges]

    def raw(info) -> bytes:
        a, blob = next((a, b) for a, b in blobs if a <= info.header_offset < a + len(b))
        h = info.header_offset - a
        assert blob[h:h + 4] == b"PK\x03\x04"
        start = h + 30 + int.from_bytes(blob[h + 26:h + 28], "little") + int.from_bytes(blob[h + 28:h + 30], "little")
        data = blob[start:start + info.file_size]
        assert zipfile.crc32(data) == info.CRC or info.CRC == 0, "damaged download"
        return data

    arrays = {}
    for k, t in want.items():
        flat = np.frombuffer(raw(infos[t.key]), dtype=t.dtype)[t.offset:]
        strides = [s * flat.itemsize for s in t.stride]
        arrays[k] = np.lib.stride_tricks.as_strided(flat, t.size, strides).copy()
    np.savez(dest / "generator.npz", **arrays)
    print("saved", dest / "generator.npz", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:3])
