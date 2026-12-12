# FloodLens AI — Binary Waterlogging Classifier

Classifies road images into `dry` or `flooded` using a pretrained MobileNetV3-Large
feature extractor. This is an experimental image classifier, not a flood-depth
sensor or a road-safety authority.

## Dataset layout

Put this `ai` folder in the root of your existing FloodLens project.

    ai/dataset/train/dry/
    ai/dataset/train/flooded/
    ai/dataset/val/dry/
    ai/dataset/val/flooded/
    ai/models/
    ai/src/

Use correctly labelled images that you have permission to use. Split by source,
location or video before training to avoid near-duplicate leakage between train
and validation. Keep classes reasonably balanced and diverse.

## Install (from FloodLens project root, with .venv activated)

PyTorch and TorchVision are already installed in your environment. Install the
remaining utilities:

    python -m pip install -r ai/requirements-ai.txt

## Validate images and folders

    python -m ai.src.prepare_dataset --data-dir ai/dataset

## Train

    python -m ai.src.train --data-dir ai/dataset --epochs 8 --batch-size 8

For CPU memory constraints, use `--batch-size 4`. The first run downloads
ImageNet pretrained weights from TorchVision. Training cannot run until you
supply labelled images in all four class/split folders.

## Predict

    python -m ai.src.predict --image path\to\road.jpg

Outputs the predicted class and raw softmax scores. Scores are not calibrated
probabilities of danger.

## Outputs

- `ai/models/waterlogging_mobilenet_v3.pth`
- `ai/models/model_metadata.json`

## Safety and evaluation

Wet asphalt, reflections, shadows, standing puddles and camera angle can confuse
the model. Evaluate on genuinely independent locations and weather conditions.
Do not use predictions for emergency navigation, and never enter floodwater to
collect images. The classifier only estimates visible waterlogging; it does not
measure water depth, current, hidden road damage or vehicle passability.
