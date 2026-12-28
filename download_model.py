"""Download and verify the pinned Sentence Transformers model next to this file."""

import hashlib
import os
from pathlib import Path

os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "120")

from huggingface_hub import HfApi, snapshot_download

MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
DEST = Path(__file__).resolve().parent / MODEL_ID.split("/")[-1]


def main():
    info = HfApi().model_info(MODEL_ID, revision=REVISION, files_metadata=True)
    if info.sha != REVISION or not info.siblings:
        raise RuntimeError("Missing or unexpected model metadata")

    # Keep the repository's own Git settings instead of the Hub's LFS rules.
    snapshot_download(
        repo_id=MODEL_ID,
        revision=REVISION,
        local_dir=DEST,
        ignore_patterns=[".gitattributes"],
        max_workers=3,
    )

    files = [f for f in info.siblings if f.rfilename != ".gitattributes"]
    for entry in files:
        path = DEST / entry.rfilename
        if path.stat().st_size != entry.size:
            raise RuntimeError(f"Incorrect size: {path}")
        if entry.lfs:
            digest = hashlib.sha256()
            expected = entry.lfs.sha256
        else:
            # Git includes a header in the blob ID of a regular file.
            digest = hashlib.sha1(f"blob {entry.size}\0".encode())
            expected = entry.blob_id
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise RuntimeError(f"Checksum mismatch: {path}")
    print(f"Verified {len(files)} files in {DEST}")


if __name__ == "__main__":
    main()
