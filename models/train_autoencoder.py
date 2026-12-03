
import numpy as np
import tensorflow as tf

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

# -------------------------------------------------
# CONFIGURATION
# -------------------------------------------------

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
EPOCHS = 10
SEED = 42

PROJECT_DIR = Path(__file__).resolve().parent.parent

BENIGN_DIR = PROJECT_DIR / "dataset" / "benign"
MALWARE_DIR = PROJECT_DIR / "dataset" / "malware"

MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"

MODEL_DIR.mkdir(parents=True,exist_ok=True)
REPORT_DIR.mkdir(parents=True,exist_ok=True)

EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}

# -------------------------------------------------
# FIND IMAGES
# -------------------------------------------------

def find_images(folder):
    if not folder.is_dir():
        raise FileNotFoundError(f"Folder not found: {folder}")

    return sorted(
        str(path) for path in folder.rglob("*")
        if path.is_file() and path.suffix.lower() in EXTENSIONS
    )


benign_images = find_images(BENIGN_DIR)
malware_images = find_images(MALWARE_DIR)

print("Benign images:", len(benign_images))
print("Malware images:", len(malware_images))

if len(benign_images) < 10 or len(malware_images) == 0:
    raise ValueError("Not enough images for training/testing.")

# -------------------------------------------------
# SPLIT BENIGN DATA
# -------------------------------------------------

benign_train, remaining = train_test_split(
    benign_images,
    test_size=0.20,
    random_state=SEED
)

benign_val, benign_test = train_test_split(
    remaining,
    test_size=0.50,
    random_state=SEED
)

print("\nBenign training:", len(benign_train))
print("Benign validation:", len(benign_val))
print("Benign testing:", len(benign_test))

# -------------------------------------------------
# IMAGE PIPELINE
# -------------------------------------------------

def load_image(path):
    image = tf.io.read_file(path)

    image = tf.image.decode_image(
        image,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(image, IMAGE_SIZE)
    image = tf.cast(image, tf.float32) / 255.0

    return image


AUTOTUNE = tf.data.AUTOTUNE


def make_dataset(paths, training=False):
    ds = tf.data.Dataset.from_tensor_slices(paths)

    if training:
        ds = ds.shuffle(
            len(paths),
            seed=SEED
        )

    ds = ds.map(
        load_image,
        num_parallel_calls=AUTOTUNE
    )

    ds = ds.batch(BATCH_SIZE)

    # Autoencoder learns to reconstruct its input
    ds = ds.map(lambda image: (image, image))

    return ds.prefetch(AUTOTUNE)


train_data = make_dataset(benign_train, True)
val_data = make_dataset(benign_val)
benign_test_data = make_dataset(benign_test)
malware_test_data = make_dataset(malware_images)

# -------------------------------------------------
# CONVOLUTIONAL AUTOENCODER
# -------------------------------------------------

inputs = tf.keras.Input(shape=(224, 224, 3))

# Encoder
x = tf.keras.layers.Conv2D(
    32, 3, strides=2, padding="same", activation="relu"
)(inputs)

x = tf.keras.layers.Conv2D(
    64, 3, strides=2, padding="same", activation="relu"
)(x)

x = tf.keras.layers.Conv2D(
    128, 3, strides=2, padding="same", activation="relu"
)(x)

x = tf.keras.layers.Conv2D(
    256, 3, strides=2, padding="same", activation="relu"
)(x)

# Decoder
x = tf.keras.layers.Conv2DTranspose(
    128, 3, strides=2, padding="same", activation="relu"
)(x)

x = tf.keras.layers.Conv2DTranspose(
    64, 3, strides=2, padding="same", activation="relu"
)(x)

x = tf.keras.layers.Conv2DTranspose(
    32, 3, strides=2, padding="same", activation="relu"
)(x)

outputs = tf.keras.layers.Conv2DTranspose(
    3, 3, strides=2, padding="same", activation="sigmoid"
)(x)

autoencoder = tf.keras.Model(inputs, outputs)

autoencoder.compile(
    optimizer="adam",
    loss="mean_squared_error"
)

autoencoder.summary()

# -------------------------------------------------
# TRAINING
# -------------------------------------------------

callbacks = [
    tf.keras.callbacks.ModelCheckpoint(
        MODEL_DIR / "best_autoencoder.keras",
        monitor="val_loss",
        save_best_only=True,
        verbose=1
    ),

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=3,
        restore_best_weights=True
    )
]

history = autoencoder.fit(
    train_data,
    validation_data=val_data,
    epochs=EPOCHS,
    callbacks=callbacks
)

# -------------------------------------------------
# LOAD BEST MODEL
# -------------------------------------------------

autoencoder = tf.keras.models.load_model(
    MODEL_DIR / "best_autoencoder.keras"
)

# -------------------------------------------------
# RECONSTRUCTION ERROR
# -------------------------------------------------

def calculate_errors(dataset):
    errors = []

    for images, _ in dataset:
        reconstructed = autoencoder.predict(
            images, verbose=0
        )

        batch_errors = np.mean(
            np.square(
                images.numpy() - reconstructed
            ),
            axis=(1, 2, 3)
        )

        errors.extend(batch_errors)

    return np.array(errors)


val_errors = calculate_errors(val_data)

benign_errors = calculate_errors(benign_test_data)
malware_errors = calculate_errors(malware_test_data)

# Threshold learned from normal validation data
threshold = float(np.percentile(val_errors, 95))

print("\nANOMALY THRESHOLD:", threshold)

# -------------------------------------------------
# ANOMALY EVALUATION
# -------------------------------------------------

y_true = np.concatenate([
    np.zeros(len(benign_errors), dtype=int),
    np.ones(len(malware_errors), dtype=int)
])

all_errors = np.concatenate([
    benign_errors,
    malware_errors
])

y_pred = (all_errors > threshold).astype(int)

print("\nANOMALY CLASSIFICATION REPORT")

report = classification_report(
    y_true,
    y_pred,
    labels=[0, 1],
    target_names=["Benign", "Anomaly"],
    zero_division=0
)

print(report)

print("\nCONFUSION MATRIX")
print(confusion_matrix(y_true, y_pred))

# -------------------------------------------------
# SAVE RESULTS
# -------------------------------------------------

autoencoder.save(
    MODEL_DIR / "autoencoder_model.keras"
)

(MODEL_DIR / "anomaly_threshold.txt").write_text(
    str(threshold),
    encoding="utf-8"
)

(REPORT_DIR / "autoencoder_report.txt").write_text(
    report,
    encoding="utf-8"
)

print("\nAUTOENCODER TRAINING COMPLETE")
print("Model saved:", MODEL_DIR)
print("Report saved:", REPORT_DIR)
