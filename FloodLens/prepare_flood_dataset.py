from pathlib import Path
import random
import shutil

source = Path(r"C:\Users\Abhishek\Downloads\Flood10k Dataset An Image Dataset for Flood Classi\Flood10k Dataset An Image Dataset for Flood Classi\Flood10k\Flood10k")
destination = Path("ai/dataset")

random.seed(42)
extensions = {".jpg", ".jpeg", ".png"}

for source_class, target_class in [("normal", "dry"), ("flooded", "flooded")]:
    src = source / source_class
    images = [p for p in src.rglob("*") if p.is_file() and p.suffix.lower() in extensions]

    if len(images) < 2:
        raise RuntimeError(f"Insufficient images in {src}: {len(images)}")

    random.shuffle(images)
    split_index = int(len(images) * 0.8)

    for split, subset in [
        ("train", images[:split_index]),
        ("val", images[split_index:])
    ]:
        target = destination / split / target_class
        target.mkdir(parents=True, exist_ok=True)

        for old in target.iterdir():
            if old.is_file() and old.suffix.lower() in extensions:
                old.unlink()

        for index, image in enumerate(subset):
            new_name = f"{target_class}_{index:05d}{image.suffix.lower()}"
            shutil.copy2(image, target / new_name)

        print(f"{split}/{target_class}: {len(subset)} images")

print("Dataset preparation finished.")
