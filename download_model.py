"""Download and verify a pinned embedding model next to this file."""

import argparse
import hashlib
import os
from pathlib import Path

os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "120")

from huggingface_hub import HfApi, snapshot_download

MODELS = {
    "minilm": (
        "sentence-transformers/all-MiniLM-L6-v2",
        "1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
    ),
    "jina": (
        "jinaai/jina-embeddings-v2-base-code",
        "516f4baf13dec4ddddda8631e019b5737c8bc250",
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", choices=MODELS, default="minilm")
    model_id, revision = MODELS[parser.parse_args().model]
    dest = Path(__file__).resolve().parent / model_id.split("/")[-1]
    info = HfApi().model_info(model_id, revision=revision, files_metadata=True)
    if info.sha != revision or not info.siblings:
        raise RuntimeError("Missing or unexpected model metadata")

    # Keep the repository's own Git settings instead of the Hub's LFS rules.
    snapshot_download(
        repo_id=model_id,
        revision=revision,
        local_dir=dest,
        ignore_patterns=[".gitattributes"],
        max_workers=3,
    )

    files = [f for f in info.siblings if f.rfilename != ".gitattributes"]
    for entry in files:
        path = dest / entry.rfilename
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
    print(f"Verified {len(files)} files in {dest}")


if __name__ == "__main__":
    main()
