# Virus Vision X

Virus Vision X is an educational malware-analysis and image-classification project combining:

- SHA-256 hashing for file fingerprinting and dataset integrity.
- CNN classification for malware-family image classification.
- Autoencoder anomaly detection for identifying samples that differ from learned image patterns.

The repository includes preprocessing, dataset splitting, training scripts, evaluation reports, and a parallel detection pipeline.

## Project documentation

- [Complete project report](docs/PROJECT_REPORT.md) — development history, source-code details, dataset, architecture, reported results, advantages, applications, limitations, and future improvements.
- [System architecture](docs/ARCHITECTURE.md) — architecture diagram and component responsibilities.

## Project structure

- models/ — CNN and autoencoder training and inference code.
- preprocessing/ — image preparation, splitting, hashing, and reports.
- src/ — shared utilities and dataset inspection.
- reports/ — selected evaluation summaries and plots.
- images/ — project image assets.

## Setup

Python 3.10 or 3.11 is recommended.

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements.txt

## Dataset layout

Place authorized research data locally in dataset/benign, dataset/malware, dataset/processed, and dataset/split (with train, validation, and test subfolders).

Datasets, executable samples, and uploads are intentionally excluded. Do not publish live malware, private data, or datasets without redistribution permission. Use an isolated environment for malware research.

## Workflow

1. Prepare and preprocess the image dataset.
2. Split data into training, validation, and test sets.
3. Generate SHA-256 hashes.
4. Train and evaluate the CNN classifier.
5. Train the autoencoder and set an anomaly threshold using validation data.
6. Run the parallel detection pipeline and review reports.

Run scripts from the project root and verify configured paths before execution.

## Model artifacts

Trained .keras and .h5 files are excluded to keep Git history lightweight. Recreate them with the training scripts or distribute approved artifacts separately with versioning and provenance.

## Limitations

This is an educational research prototype, not a replacement for endpoint protection or professional malware triage. Image-based predictions and anomaly scores are probabilistic and do not prove that a file is safe or malicious. Never execute unknown samples on a normal workstation.

## License

This project is licensed under the [MIT License](LICENSE).
