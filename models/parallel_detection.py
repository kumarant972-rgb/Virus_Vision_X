import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import tensorflow as tf


# ---------------------------------------------------------
# VIRUS VISION X - PARALLEL DETECTION ENGINE
# ---------------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"

CNN_PATH = MODEL_DIR / "cnn_model.keras"
AUTOENCODER_PATH = MODEL_DIR / "autoencoder_model.keras"
CLASS_NAMES_PATH = MODEL_DIR / "class_names.txt"
THRESHOLD_PATH = MODEL_DIR / "anomaly_threshold.txt"

IMAGE_SIZE = (224, 224)
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB safety limit


def sha256_file(file_path: Path) -> dict:
    """Calculate SHA-256 for the supplied file."""
    digest = hashlib.sha256()
    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"sha256": digest.hexdigest(), "status": "OK"}


def image_width(size_bytes: int) -> int:
    """Pick image width from file size (must match the training conversion)."""
    kb = size_bytes / 1024
    for limit, width in [
        (10, 32), (30, 64), (60, 128), (100, 256),
        (200, 384), (500, 512), (1000, 768),
    ]:
        if kb < limit:
            return width
    return 1024


def file_to_model_image(file_path: Path) -> np.ndarray:
    """
    Convert raw file bytes to a (1, 224, 224, 3) float32 array in 0-255.

    Matches the training pipeline: grayscale byte image -> bilinear resize
    -> RGB. Scaling to [0, 1] is NOT done here because the CNN has a
    Rescaling layer inside the model.
    """
    values = np.frombuffer(file_path.read_bytes(), dtype=np.uint8)

    if values.size == 0:
        raise ValueError("Input file is empty.")

    width = image_width(values.size)
    height = values.size // width

    if height == 0:
        raise ValueError(
            f"File is too small for image conversion. "
            f"At least {width} bytes are required."
        )

    # Discard the incomplete final row, as in the original preprocessing.
    gray = values[: width * height].reshape(height, width)

    image = tf.convert_to_tensor(gray[..., np.newaxis])
    image = tf.image.resize(image, IMAGE_SIZE)        # float32, 0-255
    image = tf.image.grayscale_to_rgb(image)

    return tf.expand_dims(image, axis=0).numpy()


def load_class_names() -> list[str]:
    if not CLASS_NAMES_PATH.is_file():
        raise FileNotFoundError(f"Missing class names file: {CLASS_NAMES_PATH}")

    names = [
        line.strip()
        for line in CLASS_NAMES_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if not names:
        raise ValueError("class_names.txt is empty.")

    return names


def run_cnn(image_batch: np.ndarray, class_names: list[str]) -> dict:
    """Load CNN and return the highest-scoring family prediction."""
    model = tf.keras.models.load_model(CNN_PATH, compile=False)
    predictions = model.predict(image_batch, verbose=0)[0]

    if len(predictions) != len(class_names):
        raise ValueError(
            f"CNN outputs {len(predictions)} scores, but "
            f"class_names.txt contains {len(class_names)} classes."
        )

    best_index = int(np.argmax(predictions))

    return {
        "predicted_family": class_names[best_index],
        "score": float(predictions[best_index]),
        "all_class_scores": {
            name: float(score) for name, score in zip(class_names, predictions)
        },
        "note": (
            "This is a prediction among the CNN's trained classes, "
            "not a benign-versus-malware probability."
        ),
    }


def run_autoencoder(image_batch: np.ndarray) -> dict:
    """Calculate reconstruction error and compare with saved threshold."""
    if not THRESHOLD_PATH.is_file():
        raise FileNotFoundError(f"Missing threshold file: {THRESHOLD_PATH}")

    threshold = float(THRESHOLD_PATH.read_text(encoding="utf-8").strip())
    model = tf.keras.models.load_model(AUTOENCODER_PATH, compile=False)

    # Assumes the autoencoder was trained on images scaled to [0, 1].
    scaled = image_batch / 255.0
    reconstructed = model.predict(scaled, verbose=0)

    if reconstructed.shape != scaled.shape:
        raise ValueError(
            "Autoencoder output shape does not match input shape: "
            f"{reconstructed.shape} vs {scaled.shape}"
        )

    error = float(np.mean(np.square(scaled - reconstructed)))
    is_anomaly = error > threshold

    return {
        "reconstruction_error": error,
        "threshold": threshold,
        "anomaly_flag": bool(is_anomaly),
        "interpretation": (
            "Above benign validation threshold"
            if is_anomaly
            else "At or below benign validation threshold"
        ),
        "note": (
            "Anomaly flag is not a confirmed malware verdict. "
            "It depends on the training and preprocessing distribution."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description="Virus Vision X parallel file analysis")
    parser.add_argument("file", help="Path to a file to analyze (e.g., a sample EXE or DLL)")
    args = parser.parse_args()

    file_path = Path(args.file).expanduser().resolve()

    if not file_path.is_file():
        raise FileNotFoundError(f"Input file not found: {file_path}")

    if file_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError(f"File exceeds the {MAX_FILE_SIZE // (1024 * 1024)} MB limit.")

    required_files = [CNN_PATH, AUTOENCODER_PATH, CLASS_NAMES_PATH, THRESHOLD_PATH]
    missing = [str(p) for p in required_files if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            "Required model/configuration files are missing:\n" + "\n".join(missing)
        )

    print("=" * 60)