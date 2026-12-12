from pathlib import Path
import argparse
from PIL import Image, UnidentifiedImageError

CLASSES = ("dry", "flooded")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

def inspect(root: Path, split: str, minimum: int):
    ok = True
    folder = root / split
    if not folder.is_dir():
        print(f"[ERROR] Missing: {folder}")
        return False
    for label in CLASSES:
        class_dir = folder / label
        if not class_dir.is_dir():
            print(f"[ERROR] Missing: {class_dir}")
            ok = False
            continue
        images = [p for p in class_dir.rglob("*")
                  if p.is_file() and p.suffix.lower() in EXTENSIONS]
        valid = 0
        for path in images:
            try:
                with Image.open(path) as im:
                    im.verify()
                valid += 1
            except (UnidentifiedImageError, OSError, ValueError) as exc:
                print(f"[BAD IMAGE] {path}: {exc}")
                ok = False
        print(f"{split}/{label}: {valid} readable image(s)")
        if valid < minimum:
            print(f"[WARNING] Need at least {minimum} image(s) in {split}/{label}")
            ok = False
    return ok

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, default=Path("ai/dataset"))
    parser.add_argument("--minimum-per-class", type=int, default=2)
    args = parser.parse_args()
    valid = all(inspect(args.data_dir, split, args.minimum_per_class)
                for split in ("train", "val"))
    if valid:
        print("Folder and image checks passed. Label quality and split leakage still require manual review.")
        return 0
    print("Dataset checks failed. Fix the reported issues before training.")
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
