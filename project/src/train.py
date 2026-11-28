"""
train.py
--------
Fine-tunes a pre-trained MobileNetV2 (torchvision) for mushroom species
image classification.
        
Dataset layout (PyTorch ImageFolder format):
    /content/data/<class_name>/<image>.jpg

Outputs:
    /content/models/mushroom_detector_v1.pth   -> model state_dict
    /content/models/class_indices.json         -> {"0": "class_a", "1": "class_b", ...}

Designed to run on Google Colab with a GPU runtime, but falls back to CPU
automatically if CUDA is unavailable.
"""

import json
import os
import time

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, models, transforms

# --------------------------------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------------------------------
DATA_DIR = "/content/data"
MODEL_DIR = "/content/models"
MODEL_SAVE_PATH = os.path.join(MODEL_DIR, "mushroom_detector_v1.pth")
CLASS_INDEX_SAVE_PATH = os.path.join(MODEL_DIR, "class_indices.json")

BATCH_SIZE = 32
NUM_EPOCHS = 10
LEARNING_RATE = 1e-4
VAL_SPLIT = 0.2          # 20% of the data held out for validation
IMAGE_SIZE = 224         # Standard input size for MobileNetV2
UNFREEZE_FROM_LAYER = 14  # Unfreeze features[14:] onward for fine-tuning
NUM_WORKERS = 2
RANDOM_SEED = 42

os.makedirs(MODEL_DIR, exist_ok=True)
torch.manual_seed(RANDOM_SEED)

# --------------------------------------------------------------------------
# 2. DEVICE SETUP (auto-detect GPU)
# --------------------------------------------------------------------------
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"[INFO] Using device: {device}")
if device.type == "cuda":
    print(f"[INFO] GPU: {torch.cuda.get_device_name(0)}")

# --------------------------------------------------------------------------
# 3. DATA TRANSFORMS & AUGMENTATION
# --------------------------------------------------------------------------
# ImageNet statistics — required since MobileNetV2 is pre-trained on ImageNet.
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

train_transforms = transforms.Compose([
    transforms.RandomResizedCrop(IMAGE_SIZE, scale=(0.8, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.05),
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])

# Validation data should NOT be augmented — only resized/normalized,
# so it reflects real-world inference conditions.
val_transforms = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(IMAGE_SIZE),
    transforms.ToTensor(),
    transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
])

# --------------------------------------------------------------------------
# 4. DATASET & DATALOADERS
# --------------------------------------------------------------------------
# Load the full dataset once (with train-style transforms); we'll later
# split indices into train/val subsets and swap the val subset's transform.
full_dataset = datasets.ImageFolder(root=DATA_DIR, transform=train_transforms)

num_classes = len(full_dataset.classes)
print(f"[INFO] Found {num_classes} classes: {full_dataset.classes}")
print(f"[INFO] Total images: {len(full_dataset)}")

val_size = int(len(full_dataset) * VAL_SPLIT)
train_size = len(full_dataset) - val_size
train_dataset, val_dataset = random_split(
    full_dataset,
    [train_size, val_size],
    generator=torch.Generator().manual_seed(RANDOM_SEED),
)

# The val subset currently shares the train transform (with augmentation).
# Wrap it so it uses clean, non-augmented transforms instead.
class TransformedSubset(torch.utils.data.Dataset):
    """Wraps a Subset and overrides the transform applied to each sample."""

    def __init__(self, subset, transform):
        self.subset = subset
        self.transform = transform

    def __len__(self):
        return len(self.subset)

    def __getitem__(self, idx):
        # Access the underlying ImageFolder sample path/label directly so we
        # can apply a different transform than the one baked into the dataset.
        original_dataset = self.subset.dataset
        real_idx = self.subset.indices[idx]
        path, label = original_dataset.samples[real_idx]
        image = original_dataset.loader(path)
        image = self.transform(image)
        return image, label


val_dataset = TransformedSubset(val_dataset, val_transforms)

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=NUM_WORKERS,
    pin_memory=(device.type == "cuda"),
)
val_loader = DataLoader(
    val_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=NUM_WORKERS,
    pin_memory=(device.type == "cuda"),
)

# --------------------------------------------------------------------------
# 5. MODEL SETUP — MobileNetV2, partial fine-tuning
# --------------------------------------------------------------------------
# Load MobileNetV2 pre-trained on ImageNet.
model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)

# Step 1: Freeze ALL parameters by default.
for param in model.parameters():
    param.requires_grad = False

# Step 2: Unfreeze the later feature-extraction blocks (index 14 onward).
# model.features is an nn.Sequential of InvertedResidual blocks (0..18).
# Unfreezing the later blocks lets the network adapt deeper, more
# texture/shape-specific filters to mushroom-specific visual cues,
# while keeping early, generic low-level filters (edges/colors) frozen.
for idx, layer in enumerate(model.features):
    if idx >= UNFREEZE_FROM_LAYER:
        for param in layer.parameters():
            param.requires_grad = True

# Step 3: Replace the classifier head to match the dynamic number of classes.
# The default MobileNetV2 classifier is: Dropout(0.2) -> Linear(1280, 1000).
in_features = model.classifier[1].in_features
model.classifier = nn.Sequential(
    nn.Dropout(p=0.2),
    nn.Linear(in_features, num_classes),
)
# The new classifier head is trainable by default (requires_grad=True).

model = model.to(device)

# Sanity check: report how many parameters are actually trainable.
trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
total_params = sum(p.numel() for p in model.parameters())
print(f"[INFO] Trainable params: {trainable_params:,} / {total_params:,}")

# --------------------------------------------------------------------------
# 6. LOSS, OPTIMIZER
# --------------------------------------------------------------------------
criterion = nn.CrossEntropyLoss()

# Only pass parameters that require gradients to the optimizer — this is
# both more efficient and avoids wasting memory on frozen-layer momentum buffers.
optimizer = optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()),
    lr=LEARNING_RATE,
)

# Reduce LR when validation loss plateaus, for smoother convergence.
scheduler = optim.lr_scheduler.ReduceLROnPlateau(
    optimizer, mode="min", factor=0.5, patience=2
)


# --------------------------------------------------------------------------
# 7. TRAIN / VALIDATION LOOP HELPERS
# --------------------------------------------------------------------------
def run_epoch(model, loader, criterion, optimizer=None, device="cpu"):
    """
    Runs one full pass over `loader`.
    If `optimizer` is provided, the model is put in training mode and
    weights are updated; otherwise it runs in evaluation mode (no grad).

    Returns: (average_loss, accuracy)
    """
    is_training = optimizer is not None
    model.train() if is_training else model.eval()

    running_loss = 0.0
    running_corrects = 0
    total_samples = 0

    torch.set_grad_enabled(is_training)
    for inputs, labels in loader:
        inputs = inputs.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)

        if is_training:
            optimizer.zero_grad()

        outputs = model(inputs)
        loss = criterion(outputs, labels)

        if is_training:
            loss.backward()
            optimizer.step()

        _, preds = torch.max(outputs, 1)
        running_loss += loss.item() * inputs.size(0)
        running_corrects += torch.sum(preds == labels.data).item()
        total_samples += inputs.size(0)
    torch.set_grad_enabled(True)  # restore default state

    epoch_loss = running_loss / total_samples
    epoch_acc = running_corrects / total_samples
    return epoch_loss, epoch_acc


# --------------------------------------------------------------------------
# 8. TRAINING
# --------------------------------------------------------------------------
def train_model():
    best_val_acc = 0.0
    best_state_dict = None

    print("\n[INFO] Starting training...\n" + "-" * 60)
    for epoch in range(1, NUM_EPOCHS + 1):
        start_time = time.time()

        train_loss, train_acc = run_epoch(
            model, train_loader, criterion, optimizer=optimizer, device=device
        )
        val_loss, val_acc = run_epoch(
            model, val_loader, criterion, optimizer=None, device=device
        )

        scheduler.step(val_loss)
        elapsed = time.time() - start_time

        print(
            f"Epoch [{epoch:02d}/{NUM_EPOCHS}] "
            f"| Train Loss: {train_loss:.4f} Acc: {train_acc:.4f} "
            f"| Val Loss: {val_loss:.4f} Acc: {val_acc:.4f} "
            f"| Time: {elapsed:.1f}s"
        )

        # Keep track of the best-performing weights (based on val accuracy).
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state_dict = {k: v.cpu().clone() for k, v in model.state_dict().items()}
            print(f"  -> New best validation accuracy: {best_val_acc:.4f}")

    print("-" * 60 + "\n[INFO] Training complete.")
    print(f"[INFO] Best validation accuracy: {best_val_acc:.4f}")

    # Restore best weights before saving.
    if best_state_dict is not None:
        model.load_state_dict(best_state_dict)

    return model


# --------------------------------------------------------------------------
# 9. SAVE ARTIFACTS (model weights + class index mapping)
# --------------------------------------------------------------------------
def save_artifacts(model, dataset):
    # 9a. Save model weights.
    torch.save(model.state_dict(), MODEL_SAVE_PATH)
    print(f"[INFO] Model state_dict saved to: {MODEL_SAVE_PATH}")

    # 9b. Build and save the class index mapping.
    # dataset.class_to_idx looks like: {"amanita": 0, "boletus": 1, ...}
    # We reverse it so keys are string indices and values are class names,
    # e.g. {"0": "amanita", "1": "boletus", ...} — required by the
    # prediction script to map model output indices back to class names.
    class_to_idx = dataset.class_to_idx
    idx_to_class = {str(idx): class_name for class_name, idx in class_to_idx.items()}

    with open(CLASS_INDEX_SAVE_PATH, "w") as f:
        json.dump(idx_to_class, f, indent=4)
    print(f"[INFO] Class index mapping saved to: {CLASS_INDEX_SAVE_PATH}")
    print(f"[INFO] Class mapping: {idx_to_class}")


# --------------------------------------------------------------------------
# 10. MAIN ENTRY POINT
# --------------------------------------------------------------------------
if __name__ == "__main__":
    trained_model = train_model()
    save_artifacts(trained_model, full_dataset)
