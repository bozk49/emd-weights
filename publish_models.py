import argparse
import hashlib
import io
import json
import os
import time
import zipfile
from pathlib import Path
from urllib.parse import quote

import requests
from huggingface_hub import HfApi
from github_api import github, api, repo

MODELS = [
    ("nomic-ai/CodeRankEmbed", "3c4b60807d71f79b43f3c4363786d9493691f8b1"),
    ("microsoft/unixcoder-base", "5604afdc964f6c53782a6813140ade5216b99006"),
    ("Salesforce/codet5p-110m-embedding", "d9f3a534af4252f04b10cd9f78e05037542d10f6"),
    ("codesage/codesage-small-v2", "4844c2f24b25e181aa43ca058cc73dd2622565c1"),
    ("jinaai/jina-code-embeddings-0.5b", "4db235132dafbe56a8b9c5f59b59795ecf58a4a7"),
    ("jinaai/jina-code-embeddings-1.5b", "39aeb4fb9b60f930934c78ae5d749a46287c248a"),
    ("Qwen/Qwen3-Embedding-0.6B", "97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3"),
    ("Qodo/Qodo-Embed-1-1.5B", "00edfbba8ea9f7810af5ba914c52bc26c6c4f9fc"),
    ("Alibaba-NLP/gte-modernbert-base", "e7f32e3c00f91d699e8c43b53106206bcc72bb22"),
]
ROOT = Path(__file__).resolve().parent
LIMIT = 1_800_000_000
SESSION = requests.Session()

class Segments(io.RawIOBase):
    def __init__(self, base, mode):
        self.base, self.mode, self.pos, self.size = base, mode, 0, 0
        self.handle = None
        self.index = -1
        if mode == "r":
            self.size = sum(p.stat().st_size for p in sorted(base.parent.glob(base.name + ".part*")))
    def path(self, i):
        return self.base.with_name(self.base.name + f".part{i+1:03}")
    def select(self):
        i = self.pos // LIMIT
        if i != self.index:
            if self.handle: self.handle.close()
            self.handle = self.path(i).open("r+b" if self.path(i).exists() else "w+b")
            self.index = i
        self.handle.seek(self.pos % LIMIT)
    def tell(self): return self.pos
    def seekable(self): return True
    def readable(self): return True
    def writable(self): return True
    def seek(self, offset, whence=0):
        self.pos = [0, self.pos, self.size][whence] + offset
        if self.pos < 0: raise ValueError("negative seek")
        return self.pos
    def write(self, data):
        view = memoryview(data)
        total = len(view)
        while view:
            self.select()
            n = min(len(view), LIMIT - self.pos % LIMIT)
            self.handle.write(view[:n])
            self.pos += n
            self.size = max(self.size, self.pos)
            view = view[n:]
        return total
    def read(self, n=-1):
        n = min(self.size-self.pos, n if n >= 0 else self.size)
        out = bytearray()
        while n > 0:
            self.select()
            chunk = self.handle.read(min(n, LIMIT-self.pos % LIMIT))
            if not chunk: raise IOError("Truncated segment")
            out.extend(chunk)
            self.pos += len(chunk)
            n -= len(chunk)
        return bytes(out)
    def close(self):
        if self.handle: self.handle.close(); self.handle = None
        super().close()

def build(model, rev, folder):
    info = HfApi(token=False).model_info(model, revision=rev, files_metadata=True)
    assert info.sha == rev
    files = [f for f in info.siblings if f.rfilename != ".gitattributes"]
    archive = folder / (model.split("/")[-1] + ".zip")
    print("Building", model, sum(f.size for f in files), flush=True)
    buf = Segments(archive, "w")
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for f in sorted(files, key=lambda x: -x.size):
            path = f.rfilename
            assert not path.startswith("/") and ".." not in Path(path).parts
            h = hashlib.sha256() if f.lfs else hashlib.sha1(f"blob {f.size}\0".encode())
            expected = f.lfs.sha256 if f.lfs else f.blob_id
            count = 0
            url = f"https://huggingface.co/{model}/resolve/{rev}/{quote(path)}"
            print("Reading", path, flush=True)
            with z.open(model.split("/")[-1] + "/" + path, "w", force_zip64=f.size >= 2**31) as out:
                for attempt in range(6):
                    try:
                        headers = {"Range": f"bytes={count}-"} if count else {}
                        with SESSION.get(url, headers=headers, stream=True, timeout=(30, 180)) as r:
                            if r.status_code != (206 if count else 200):
                                raise IOError(f"HTTP {r.status_code}")
                            for chunk in r.iter_content(1024 * 1024):
                                out.write(chunk)
                                h.update(chunk)
                                count += len(chunk)
                        if count == f.size:
                            break
                    except (requests.RequestException, IOError) as exc:
                        print("Retry", type(exc).__name__, count, flush=True)
                        time.sleep(min(30, 2 ** attempt))
            if count != f.size or h.hexdigest() != expected:
                raise RuntimeError(f"Checksum or size mismatch for {path}")
    buf.seek(0)
    with zipfile.ZipFile(buf) as z:
        assert z.testzip() is None
    buf.close()
    parts = sorted(folder.glob(archive.name + ".part*"))
    if len(parts) == 1:
        parts[0].rename(archive)
        parts = [archive]
    return parts, (info.card_data or {}).get("license", "see model card"), len(files)

def parts_for(archive):
    size = archive.stat().st_size
    if size <= LIMIT:
        return [archive]
    parts = []
    with archive.open("rb") as source:
        i = 1
        while chunk := source.read(8 * 1024 * 1024):
            part = archive.with_name(archive.name + f".part{i:03}")
            with part.open("wb") as out:
                written = 0
                while chunk:
                    out.write(chunk)
                    written += len(chunk)
                    if written + 8 * 1024 * 1024 > LIMIT:
                        break
                    chunk = source.read(8 * 1024 * 1024)
            parts.append(part)
            i += 1
    return parts

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def publish(model, rev):
    folder = ROOT / "staging" / model.split("/")[-1]
    folder.mkdir(parents=True, exist_ok=True)
    archive = folder / (model.split("/")[-1] + ".zip")
    state = folder / "state.json"
    if state.exists():
        meta = json.loads(state.read_text())
        parts = [folder / p["name"] for p in meta["parts"]]
        assert all(p.exists() and digest(p) == item["sha256"] for p, item in zip(parts, meta["parts"]))
    else:
        parts, license_id, count = build(model, rev, folder)
        combined = hashlib.sha256()
        for p in parts:
            with p.open("rb") as f:
                for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
                    combined.update(chunk)
        sha = combined.hexdigest()
        meta = {"model": model, "revision": rev, "license": license_id, "files": count,
                "sha256": sha, "parts": [{"name": p.name, "size": p.stat().st_size, "sha256": digest(p)} for p in parts]}
        state.write_text(json.dumps(meta, indent=2))
    tag = "weights-" + model.split("/")[-1].lower() + "-" + rev[:7]
    releases = github("GET", api + "/releases?per_page=100")
    existing = [r for r in releases if r["tag_name"] == tag]
    body = (f"Source: https://huggingface.co/{model}/tree/{rev}\n\n"
            f"License: {meta['license']}. See the original model card and license terms.\n\n"
            f"ZIP SHA-256: `{meta['sha256']}`\n\n")
    body += ("Download all parts and concatenate them in numeric order to recover the ZIP. "
             "Use `python download_weights.py` from the repository for automatic download and extraction."
             if len(parts) > 1 else "Download the ZIP asset and extract it normally.")
    if existing:
        release = existing[0]
        if not release["draft"]:
            assert len(release["assets"]) == len(parts)
            print("Already published", tag, flush=True)
            return meta, tag
    else:
        release = github("POST", api + "/releases", json={"tag_name": tag, "name": model.split("/")[-1],
            "target_commitish": "main", "draft": True, "body": body})
    for p in parts:
        assets = github("GET", release["assets_url"])
        matched = [a for a in assets if a["name"] == p.name and a["state"] == "uploaded"]
        if matched:
            asset = matched[0]
        else:
            print("Uploading", p.name, p.stat().st_size, flush=True)
            with p.open("rb") as f:
                asset = github("POST", release["upload_url"].split("{")[0], params={"name": p.name},
                    data=f, headers={"Content-Type": "application/octet-stream", "Content-Length": str(p.stat().st_size)})
        assert asset["size"] == p.stat().st_size and asset["state"] == "uploaded"
        assert asset.get("digest") in (None, "sha256:" + digest(p))
    github("PATCH", release["url"], json={"draft": False, "body": body})
    print("Published", tag, flush=True)
    return meta, tag

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=len(MODELS))
    args = parser.parse_args()
    for model, rev in MODELS[args.start:args.end]:
        meta, tag = publish(model, rev)
        meta["tag"] = tag
        manifest = ROOT / "manifest.json"
        data = json.loads(manifest.read_text()) if manifest.exists() else {}
        data[model] = meta
        manifest.write_text(json.dumps(data, indent=2) + "\n")
        # Release assets and the manifest are now verified. Recycle staging.
        import subprocess
        stage = ROOT / "staging" / model.split("/")[-1]
        for p in stage.iterdir():
            if p.is_file():
                p.unlink()
        stage.rmdir()
