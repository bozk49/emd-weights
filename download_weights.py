"""Download and verify model ZIP releases. Python 3.11+, no dependencies."""
import argparse
import hashlib
import json
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = "bozk49/emd-weights"

def download(model, meta, output):
    output.mkdir(parents=True, exist_ok=True)
    name = model.split("/")[-1]
    archive = output / (name + ".zip")
    if archive.exists():
        with archive.open("rb") as stream:
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
        if checksum != meta["sha256"]:
            raise FileExistsError(f"Existing archive has an unexpected checksum: {archive}")
        print(f"Using verified archive {archive}", flush=True)
    else:
        fetch_archive(meta, archive)
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            destination = (output / item.filename).resolve()
            if not destination.is_relative_to(output.resolve()):
                raise ValueError("Unsafe ZIP path")
        z.extractall(output)
    print(f"Verified and extracted {archive}", flush=True)

def fetch_archive(meta, archive):
    created = False
    try:
        h = hashlib.sha256()
        with archive.open("xb") as out:
            created = True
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
        if created and archive.exists():
            archive.unlink()
        raise

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", help="Full Hugging Face model ID or all; omit to list models")
    parser.add_argument("--out", type=Path, default=Path("models"))
    args = parser.parse_args()
    manifest = json.loads((ROOT / "weights-manifest.json").read_text(encoding="utf-8"))
    if not args.model:
        print("\n".join(manifest))
        return
    if args.model == "all":
        selected = list(manifest)
    elif args.model in manifest:
        selected = [args.model]
    else:
        parser.error(f"Unknown model: {args.model}")
    failures = []
    for index, model in enumerate(selected, 1):
        print(f"[{index}/{len(selected)}] {model}", flush=True)
        try:
            download(model, manifest[model], args.out)
        except Exception as exc:
            print(f"Failed {model}: {exc}", flush=True)
            failures.append(model)
    if failures:
        raise SystemExit(f"Failed models: {', '.join(failures)}")

if __name__ == "__main__":
    main()
