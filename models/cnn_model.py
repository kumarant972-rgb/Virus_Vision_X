import sys
import csv
from pathlib import Path

import numpy as np
import tensorflow as tf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight

# ---------------------------------------------------------------- config
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
EPOCHS = 6
SEED = 42

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR if (SCRIPT_DIR / "dataset").exists() or (SCRIPT_DIR / "data").exists() else SCRIPT_DIR.parent

MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------- paths
def pick(root, names):
    for name in names:
        if (root / name).is_dir():
            return root / name
    return None


def find_split_root():
    """Use the path given on the command line, else search common locations."""
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).resolve()

    for base in (SCRIPT_DIR, SCRIPT_DIR.parent):
        for rel in ("data/split", "dataset/split", "data", "dataset"):
            root = base / rel
            if pick(root, ["train"]) and pick(root, ["test"]):
                return root
    return None


SPLIT_ROOT = find_split_root()
if SPLIT_ROOT is None:
    raise FileNotFoundError(
        "Could not find a folder containing train/ and test/. "
        "Run: python train_cnn.py <path_to_split_folder>"
    )

TRAIN_DIR = pick(SPLIT_ROOT, ["train"])
VAL_DIR = pick(SPLIT_ROOT, ["validation", "val", "valid"])
TEST_DIR = pick(SPLIT_ROOT, ["test"])

if not (TRAIN_DIR and VAL_DIR and TEST_DIR):
    raise FileNotFoundError(
        f"{SPLIT_ROOT} must contain train/, validation (or val)/, and test/ folders."
    )

print("PROJECT DIRECTORY:", PROJECT_DIR)
print("SPLIT ROOT       :", SPLIT_ROOT)
print("Train / Val / Test:", TRAIN_DIR.name, VAL_DIR.name, TEST_DIR.name)

class_names = sorted(f.name for f in TRAIN_DIR.iterdir() if f.is_dir())
if not class_names:
    raise FileNotFoundError(f"No class subfolders found in {TRAIN_DIR}")
print("Classes:", class_names)


# ---------------------------------------------------------------- data
def load(directory, shuffle):
    return tf.keras.utils.image_dataset_from_directory(
        directory,
        image_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        class_names=class_names,
        label_mode="int",
        shuffle=shuffle,
        seed=SEED,
    )


train_data = load(TRAIN_DIR, shuffle=False)
val_data = load(VAL_DIR, shuffle=False)
test_data = load(TEST_DIR, shuffle=False)

AUTOTUNE = tf.data.AUTOTUNE
train_data = train_data.prefetch(AUTOTUNE)
val_data = val_data.prefetch(AUTOTUNE)
test_data = test_data.prefetch(AUTOTUNE)


# ---------------------------------------------------------------- model
data_augmentation = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.1),
    tf.keras.layers.RandomZoom(0.1),
])


def conv_block(filters):
    return [
        tf.keras.layers.Conv2D(filters, 3, padding="same", use_bias=False),
        tf.keras.layers.BatchNormalization(),
        tf.keras.layers.Activation("relu"),
        tf.keras.layers.MaxPooling2D(),
    ]


model = tf.keras.models.Sequential([
    tf.keras.layers.Input(shape=(*IMAGE_SIZE, 3)),
    data_augmentation,
    tf.keras.layers.Rescaling(1.0 / 255),

    *conv_block(32),
    *conv_block(64),
    *conv_block(128),
    *conv_block(256),

    tf.keras.layers.GlobalAveragePooling2D(),
    tf.keras.layers.Dense(128, activation="relu"),
    tf.keras.layers.Dropout(0.4),
    tf.keras.layers.Dense(len(class_names), activation="softmax"),
])

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)
model.summary()


# ---------------------------------------------------------------- training
callbacks = [
    tf.keras.callbacks.ModelCheckpoint(
        MODEL_DIR / "best_cnn_model.keras",
        monitor="val_accuracy", save_best_only=True, verbose=1,
    ),
    tf.keras.callbacks.EarlyStopping(
        monitor="val_accuracy", patience=3, restore_best_weights=True,
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss", factor=0.5, patience=2, verbose=1,
    ),
]
# Calculate class weights
y_train = np.concatenate([
    y.numpy() for _, y in train_data
])

class_weights = compute_class_weight(
    class_weight="balanced",
    classes=np.arange(len(class_names)),
    y=y_train
)

class_weights = {
    i: float(weight)
    for i, weight in enumerate(class_weights)
}

print("\nCLASS WEIGHTS:")
for name, weight in zip(class_names, class_weights.values()):
    print(name, ":", round(weight, 3))

history = model.fit(
    train_data,
    validation_data=val_data,
    epochs=EPOCHS,
    class_weight=class_weights,
    callbacks=callbacks
)


# ---------------------------------------------------------------- evaluation
test_loss, test_acc = model.evaluate(test_data)
print("\nCNN TRAINING COMPLETE")
print("Test Loss    :", test_loss)
print("Test Accuracy:", test_acc)

y_true = np.concatenate([y.numpy() for _, y in test_data])
y_pred = np.argmax(model.predict(test_data), axis=1)

report = classification_report(y_true, y_pred, target_names=class_names, digits=4)
print("\n", report)
(REPORT_DIR / "classification_report.txt").write_text(report, encoding="utf-8")

cm = confusion_matrix(y_true, y_pred)

fig, ax = plt.subplots(figsize=(6, 6))
ax.imshow(cm, cmap="Blues")
ax.set_xticks(range(len(class_names)))
ax.set_yticks(range(len(class_names)))
ax.set_xticklabels(class_names, rotation=45, ha="right")
ax.set_yticklabels(class_names)
ax.set_xlabel("Predicted")
ax.set_ylabel("Actual")
ax.set_title("Confusion Matrix")
for i in range(cm.shape[0]):
    for j in range(cm.shape[1]):
        ax.text(j, i, cm[i, j], ha="center", va="center",
                color="white" if cm[i, j] > cm.max() / 2 else "black")
fig.tight_layout()
fig.savefig(REPORT_DIR / "confusion_matrix.png", dpi=150)
plt.close(fig)

# training curves
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].plot(history.history["accuracy"], label="train")
axes[0].plot(history.history["val_accuracy"], label="val")
axes[0].set_title("Accuracy")
axes[0].set_xlabel("Epoch")
axes[0].legend()
axes[1].plot(history.history["loss"], label="train")
axes[1].plot(history.history["val_loss"], label="val")
axes[1].set_title("Loss")
axes[1].set_xlabel("Epoch")
axes[1].legend()
fig.tight_layout()
fig.savefig(REPORT_DIR / "training_curves.png", dpi=150)
plt.close(fig)

# per-epoch history
with open(REPORT_DIR / "training_history.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    keys = list(history.history.keys())
    writer.writerow(["epoch"] + keys)
    for epoch in range(len(history.history[keys[0]])):
        writer.writerow([epoch + 1] + [history.history[k][epoch] for k in keys])


# ---------------------------------------------------------------- save
model.save(MODEL_DIR / "cnn_model.keras")
(MODEL_DIR / "class_names.txt").write_text("\n".join(class_names), encoding="utf-8")

print("\nModel saved to :", MODEL_DIR)
print("Reports saved to:", REPORT_DIR)

print("\nBENIGN CLASS VERIFICATION")

for folder in [TRAIN_DIR, VAL_DIR, TEST_DIR]:
    benign_dir = folder / "benign"

    print("\nLocation:", folder)
    print("Benign exists:", benign_dir.exists())

    if benign_dir.exists():
        print("Benign images:", len(list(benign_dir.glob("*"))))