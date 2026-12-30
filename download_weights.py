"""Download and verify model ZIP releases. Python 3.11+, no dependencies."""
import argparse
import hashlib
import json
import shutil
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = "bozk49/emd-weights"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", help="Full Hugging Face model ID; omit to list models")
    parser.add_argument("--out", type=Path, default=Path("models"))
    args = parser.parse_args()
    manifest = json.loads((ROOT / "weights-manifest.json").read_text(encoding="utf-8"))
    if not args.model:
        print("\n".join(manifest))
        return
    meta = manifest[args.model]
    args.out.mkdir(parents=True, exist_ok=True)
    name = args.model.split("/")[-1]
    archive = args.out / (name + ".zip")
    if archive.exists():
        raise FileExistsError(archive)
    try:
        h = hashlib.sha256()
        with archive.open("xb") as out:
            for part in meta["parts"]:
                url = f"https://github.com/{REPO}/releases/download/{meta['tag']}/{part['name']}"
                digest = hashlib.sha256()
                size = 0
                with urllib.request.urlopen(url, timeout=120) as response:
                    while chunk := response.read(1024 * 1024):
                        out.write(chunk)
                        h.update(chunk)
                        digest.update(chunk)
                        size += len(chunk)
                if size != part["size"] or digest.hexdigest() != part["sha256"]:
                    raise ValueError(f"Invalid part: {part['name']}")
        if h.hexdigest() != meta["sha256"]:
            raise ValueError("Invalid archive checksum")
    except Exception:
        if archive.exists():
            archive.unlink()
        raise
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            destination = (args.out / item.filename).resolve()
            if not destination.is_relative_to(args.out.resolve()):
                raise ValueError("Unsafe ZIP path")
        z.extractall(args.out)
    print(f"Verified and extracted {archive}")

if __name__ == "__main__":
    main()
