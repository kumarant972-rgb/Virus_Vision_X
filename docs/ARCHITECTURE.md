# Virus Vision X — System Architecture

Virus Vision X is an educational AI-assisted malware-analysis prototype. Its detection pipeline processes a user-provided file through three complementary paths: SHA-256 hashing, CNN classification, and autoencoder-based anomaly detection.

## High-level architecture

```mermaid
flowchart LR
    A["User uploads file<br/>EXE / benign sample"] --> B["Input validation<br/>type, size, safe handling"]
    B --> C["Preprocessing<br/>binary-to-image / grayscale<br/>resize 224 × 224<br/>normalization"]

    C --> H["SHA-256 hashing<br/>file fingerprint"]
    C --> N["CNN model<br/>malware-family classification"]
    C --> E["Autoencoder<br/>anomaly score"]

    H --> I["Analysis & decision layer"]
    N --> I
    E --> I

    I --> J["Combine hash, class,<br/>confidence and anomaly signals"]
    J --> K["Prediction and risk report"]
    K --> L["Flask web dashboard"]
    L --> M["Scan history / results"]
```

## Component responsibilities

| Component | Responsibility | Output |
|---|---|---|
| Input validation | Accept and validate the submitted file | Validated input |
| Preprocessing | Convert supported file data into normalized image input | 224 × 224 model input |
| SHA-256 | Calculate a stable cryptographic file digest | SHA-256 hash |
| CNN | Predict a malware family from the processed image | Class probabilities |
| Autoencoder | Measure reconstruction error to flag unusual patterns | Anomaly score |
| Analysis layer | Interpret model outputs and apply configured thresholds | Risk assessment |
| Flask dashboard | Present results and scan history | User-facing report |

## Data and model workflow

1. Keep authorized benign and malware research datasets in the local `dataset/` directory.
2. Preprocess images and split data into training, validation, and test sets.
3. Train the CNN and autoencoder using training data; use validation data for model selection and threshold tuning.
4. Evaluate with held-out test data, including precision, recall, F1-score, and a confusion matrix.
5. At scan time, process the submitted file and pass the relevant input to the parallel analysis components.
6. Present the hash, CNN prediction, confidence, anomaly score, and risk assessment in the dashboard.

## Repository layout

- `models/` — model training, inspection, and parallel detection scripts.
- `preprocessing/` — dataset preparation, splitting, and hashing scripts.
- `src/` — shared utilities and dataset inspection.
- `reports/` — selected dataset and evaluation summaries.
- `app.py` — Flask application entry point (when present in the project checkout).

## Important notes

- The CNN and autoencoder analyze image representations; their outputs are probabilistic, not proof that a file is safe or malicious.
- SHA-256 identifies file content but does not independently determine whether a file is malicious.
- A combined risk decision should be based on explicitly documented thresholds and validated test results.
- Never execute unknown samples on a normal workstation. Use an isolated, controlled malware-analysis environment.
- Datasets, executable samples, uploads, secrets, and trained model binaries are intentionally not included in this public source repository.
