# Virus Vision X — Complete Project Documentation

> **Project type:** Educational AI-assisted malware-analysis and image-classification prototype  
> **Repository:** [kumarant972-rgb/Virus_Vision_X](https://github.com/kumarant972-rgb/Virus_Vision_X)  
> **Branch:** `main`  
> **License:** MIT  
> **Documentation status:** Based on the source files and reports currently published in this repository, plus development results reported by the project author.

---

## 1. Abstract

Virus Vision X is an educational project that explores how machine learning and file-integrity techniques can support malware research. It combines three analysis approaches: SHA-256 hashing, a Convolutional Neural Network (CNN), and a convolutional autoencoder.

The image-processing pipeline prepares benign and malware image datasets for model training. The CNN learns to classify samples into the classes represented in its training dataset. The autoencoder is trained on benign images and uses reconstruction error to identify inputs that differ from the learned benign pattern. SHA-256 generates a digital fingerprint for each file and can help identify duplicate or changed files.

The project includes scripts for preprocessing, dataset splitting, hashing, CNN training, autoencoder training, dataset inspection, and a parallel-analysis entry point. It is intended for learning and controlled research. It is not a production antivirus product and does not guarantee detection of all malware.

## 2. Problem statement

Traditional signature-based detection depends on known signatures and can struggle with previously unseen or modified samples. This project studies a complementary experimental workflow:

- use image representations as inputs to deep-learning models;
- use a CNN to classify known training classes;
- use an autoencoder to measure how unusual an input appears relative to benign training data;
- use SHA-256 to identify exact file content and support integrity checks;
- present analysis outputs in a form that can later be connected to a user interface.

The project does not claim that image classification replaces static or dynamic malware analysis. A model prediction is evidence for investigation, not a definitive security verdict.

## 3. Objectives

1. Build a structured benign and malware image dataset.
2. Preprocess supported images into a consistent 224 × 224 RGB format.
3. divide data into training, validation, and test subsets.
4. Calculate SHA-256 hashes and detect duplicate processed images.
5. Train a CNN for multi-class malware-family image classification.
6. Train a convolutional autoencoder on benign images and evaluate reconstruction-error-based anomaly detection.
7. Explore a combined analysis pipeline.
8. produce repeatable reports that help assess model performance and dataset quality.
9. Publish the source code and documentation in a public GitHub repository under the MIT License.

## 4. Repository and development history

The project source is published in the public repository:

**[Open Virus Vision X on GitHub](https://github.com/kumarant972-rgb/Virus_Vision_X)**

The project was prepared for public source-code sharing. The repository excludes local datasets, executable samples, uploads, virtual environments, secrets, and trained model binaries. This keeps the public repository smaller and reduces the risk of accidentally distributing malware samples or data without redistribution rights.

### 4.1 Main published folders

| Path | Purpose |
|---|---|
| `models/` | CNN, autoencoder, model inspection, and detection scripts |
| `preprocessing/` | Image preprocessing, dataset splitting, hashing, and dataset reports |
| `src/` | Shared utilities and dataset inspection |
| `reports/` | Selected dataset summaries |
| `docs/` | Project architecture and documentation |
| `README.md` | Project overview and setup instructions |
| `requirements.txt` | Python package dependencies |
| `LICENSE` | MIT License |

### 4.2 Development changes represented in the repository

The published source and documentation show these development stages:

1. **Dataset organization:** created separate benign, malware, processed, and split dataset areas.
2. **Preprocessing:** added scripts to read supported image formats, convert to RGB, resize to 224 × 224, and save processed PNG files.
3. **Dataset splitting:** implemented a seeded 70% training, 15% validation, and remaining 15% test split for each class.
4. **Hashing:** added SHA-256 hashing with chunk-based file reading, four worker threads, duplicate identification, and CSV output.
5. **CNN model:** implemented a multi-layer convolutional classifier with augmentation, normalization, class weighting, callbacks, and evaluation reports.
6. **Autoencoder:** implemented a convolutional encoder-decoder trained using benign images, with a validation-derived reconstruction-error threshold.
7. **Parallel-analysis work:** added a file-analysis script containing hash, CNN, and autoencoder helper functions and input/model checks.
8. **Public documentation:** added the architecture diagram and this project report.
9. **Open-source publication:** added the MIT License.

## 5. Dataset description and research data

The published dataset summary reports:

| Dataset category | Image count |
|---|---:|
| Malware images | 9,347 |
| Benign images | 500 |
| **Total** | **9,847** |

The malware dataset contains 25 family folders. The benign dataset contains 500 images.

### 5.1 Malware family classes

The published class-count report includes:

Adialer.C, Agent.FYI, Allaple.A, Allaple.L, Alueron.gen!J, Autorun.K, C2LOP.gen!g, C2LOP.P, Dialplatform.B, Dontovo.A, Fakerean, Instantaccess, Lolyda.AA1, Lolyda.AA2, Lolyda.AA3, Lolyda.AT, Malex.gen!J, Obfuscator.AD, Rbot!gen, Skintrim.N, Swizzor.gen!E, Swizzor.gen!I, VB.AT, Wintrim.BX, and Yuner.A.

### 5.2 Published dataset split

The committed `reports/dataset_report.csv` records this split:

| Split | Benign | Malware | Total |
|---|---:|---:|---:|
| Training | 350 | 6,532 | 6,882 |
| Validation | 75 | 1,390 | 1,465 |
| Testing | 75 | 1,425 | 1,500 |
| **Total** | **500** | **9,347** | **9,847** |

The split script uses a fixed random seed (42), which makes the split reproducible when the input dataset and file ordering are unchanged.

**Dataset limitation:** the malware classes are imbalanced. For example, the published class-count report shows 2,957 Allaple.A images and 80 Skintrim.N images. Class weighting is therefore included in CNN training, but class-wise precision and recall should still be reviewed.

## 6. Technologies and libraries

The published `requirements.txt` includes:

- Python
- TensorFlow / Keras — deep-learning model creation and training
- NumPy — numerical arrays and image data
- Pillow — image loading, conversion, and resizing
- Matplotlib — training curves and confusion-matrix visualization
- scikit-learn — class weighting and model evaluation metrics

The project also uses Python standard-library modules including `hashlib`, `csv`, `pathlib`, `concurrent.futures`, `argparse`, and `json`.

## 7. Program and module details

### 7.1 Image preprocessing — `preprocessing/preprocess_images.py`

**Purpose:** standardize source images before model training.

**Process:**
1. Reads images from the benign and malware dataset folders.
2. Accepts PNG, JPG, JPEG, and BMP formats.
3. Converts each image to RGB.
4. Resizes it to 224 × 224 pixels using Pillow's Lanczos resampling.
5. Saves the processed image as PNG in the corresponding processed class folder.
6. Tracks processed and failed image counts.

**Why it matters:** models need consistent input dimensions and channel formats. Preprocessing reduces variation caused by different image sizes and color modes.

### 7.2 Dataset splitting — `preprocessing/split_dataset.py`

**Purpose:** create separate training, validation, and testing folders.

**Process:**
- Reads processed benign and malware class folders.
- Shuffles each class using random seed 42.
- Assigns approximately 70% to training, 15% to validation, and the remainder to testing.
- Copies images into the corresponding split folders.

**Why it matters:** training data fits model parameters, validation data supports model selection and threshold tuning, and test data estimates performance on held-out examples.

**Recommended improvement:** use group-aware splitting if multiple images come from the same original file or source. Otherwise, near-duplicate samples may appear in different splits and inflate performance.

### 7.3 SHA-256 hashing — `preprocessing/hash_dataset.py`

**Purpose:** create file fingerprints for processed dataset images and identify exact duplicates.

**Process:**
1. Finds supported image files under `dataset/processed`.
2. Reads each file in 1 MB chunks.
3. Calculates a SHA-256 digest.
4. Uses a four-worker thread pool to process files.
5. Compares digests to find exact duplicates.
6. Writes file name, hash, status, and duplicate reference to `reports/hash_report.csv`.

**Output:** a CSV hash report containing UNIQUE, DUPLICATE, or error status values.

**Important distinction:** SHA-256 is an integrity and identity mechanism. A hash alone does not tell whether a file is malicious.

### 7.4 CNN classification — `models/cnn_model.py`

**Purpose:** classify processed images into the classes represented by the training folder structure.

**Published configuration:**
- Image size: 224 × 224
- Batch size: 16
- Epoch limit: 6
- Random seed: 42
- Optimizer: Adam
- Learning rate: 0.001
- Loss: sparse categorical cross-entropy
- Output activation: softmax

**Network design:**
1. Input layer for a 224 × 224 × 3 image.
2. Data augmentation using random horizontal flips, rotations, and zoom.
3. Rescaling to the 0–1 range.
4. Four convolution blocks with 32, 64, 128, and 256 filters.
5. Each block uses convolution, batch normalization, ReLU activation, and max pooling.
6. Global average pooling.
7. Dense layer with 128 units and ReLU.
8. Dropout with rate 0.4.
9. Softmax output with one score per training class.

**Training improvements in the code:**
- class weights to reduce the effect of class imbalance;
- model checkpointing to retain the best validation-accuracy model;
- early stopping to reduce unnecessary training;
- learning-rate reduction when validation loss stops improving.

**Evaluation outputs defined by the code:**
- test loss and test accuracy;
- precision, recall, and F1-score by class;
- confusion matrix image;
- training and validation accuracy/loss curves;
- per-epoch training history CSV;
- saved CNN model and class-name list.

**Interpretation:** the CNN predicts among its trained classes. Its highest softmax score is not automatically a calibrated probability that a file is malware, and it is not a benign-versus-malware probability unless the model was explicitly trained and evaluated for that binary task.

### 7.5 Autoencoder anomaly detection — `models/train_autoencoder.py`

**Purpose:** learn a representation of benign images and flag inputs with unusually high reconstruction error.

**Training approach:**
- Loads benign images for training, validation, and benign testing.
- Uses malware images as an additional anomaly evaluation set.
- Resizes images to 224 × 224 and scales pixel values to 0–1.
- Trains a convolutional encoder-decoder to reconstruct its input.
- Uses mean squared error as the reconstruction loss.
- Saves the best model using validation loss and early stopping.

**Encoder:** convolution layers with 32, 64, 128, and 256 filters, progressively reducing spatial resolution.

**Decoder:** transposed convolution layers reconstruct the image back to three channels.

**Threshold:** the script calculates the 95th percentile of benign validation reconstruction errors. Errors above this threshold are flagged as anomalies.

**Evaluation:** the script compares benign test errors and malware image errors against the threshold and generates a classification report and confusion matrix.

**Interpretation:** an anomaly is an input that differs from the model's learned benign-image distribution. An anomaly is not automatically malware, and a low anomaly score does not prove that a file is safe.

### 7.6 Parallel detection — `models/parallel_detection.py`

The published file defines helper functions for:
- SHA-256 calculation of a supplied file;
- converting raw file bytes into a resized image tensor;
- loading CNN class names;
- CNN prediction;
- autoencoder reconstruction-error calculation and threshold comparison;
- input-file existence and 50 MB size checks;
- checking that required model and configuration files exist.

The source currently published on GitHub ends in the main routine after its initial validation and separator output. The complete orchestration that submits the three analysis functions to a thread pool and combines their results is **not present in the current published version**. The file imports `ThreadPoolExecutor`, but the retrieved source does not yet use it to run the three tasks. The author has reported successful local runs of the hashing, CNN, and autoencoder components; those local results should not be confused with a verified end-to-end run of the current GitHub copy.

**Important engineering check:** the file-to-image conversion and normalization used at inference must exactly match the data conversion used to train each model. The published autoencoder training script loads image files, while the detection helper converts raw file bytes. This preprocessing consistency needs to be resolved and tested before relying on combined inference.

## 8. System architecture explanation

The architecture is organized into input preparation, analysis components, and result reporting.

```mermaid
flowchart TD
    A["Input file / research sample"] --> B["Input validation"]
    B --> C["Input conversion and preprocessing"]
    C --> H["SHA-256 fingerprint"]
    C --> N["CNN class prediction"]
    C --> E["Autoencoder reconstruction error"]
    H --> R["Result aggregation layer"]
    N --> R
    E --> R
    R --> O["Analysis report"]
    O --> U["Command-line output / future web interface"]
```

### 8.1 Input layer
Receives a sample path and checks that the file exists and does not exceed the configured size limit. Research samples should be handled only in an isolated environment.

### 8.2 Preprocessing layer
Converts the input into the representation expected by the trained models. The same conversion rules must be used during training and inference.

### 8.3 Parallel analysis components
- **Hashing branch:** calculates a SHA-256 digest.
- **CNN branch:** predicts one of the learned image classes.
- **Autoencoder branch:** calculates reconstruction error and compares it with a validation-derived threshold.

### 8.4 Result aggregation
A completed aggregator should retain each component's raw output and apply documented rules to produce a summary. It should not silently treat a hash, CNN score, or anomaly score as a definitive malware verdict.

### 8.5 Reporting layer
A report should contain the input filename, SHA-256 digest, CNN predicted class and score, autoencoder reconstruction error and threshold, warnings, and timestamp. A future web interface can display these fields and scan history.

## 9. Research results and current outputs

### 9.1 Results supported by the published repository

The current GitHub reports support the following dataset totals and split counts:

- 9,347 malware images;
- 500 benign images;
- 9,847 images overall;
- 6,882 training images;
- 1,465 validation images;
- 1,500 test images.

The published scripts are configured to generate:
- `reports/hash_report.csv` — hash and duplicate report;
- `reports/classification_report.txt` — CNN class-wise metrics;
- `reports/confusion_matrix.png` — CNN confusion matrix;
- `reports/training_curves.png` — CNN accuracy and loss curves;
- `reports/training_history.csv` — CNN epoch history;
- `reports/autoencoder_report.txt` — autoencoder anomaly evaluation;
- `models/anomaly_threshold.txt` — learned anomaly threshold.

Generated model binaries and some runtime reports are excluded from the public repository by design, so they must be generated locally to inspect the actual evaluation results.

### 9.2 Author-reported experiment result

During development, the author reported a CNN test accuracy of approximately **94%** and reported that the hashing, CNN, and autoencoder scripts ran successfully on the local machine.

This is recorded as an author-reported result, not as an independently verified result from the committed GitHub evaluation files. The current public repository does not include the corresponding classification report, confusion matrix, or test-run log needed to independently confirm the 94% figure.

For a formal project submission, include the exact test report and confusion matrix produced by the final model. Also report per-class precision, recall, and F1-score, especially for the smaller malware classes.

### 9.3 What the results mean

The dataset report demonstrates that the project has a structured dataset and reproducible split configuration. The training scripts provide a framework for evaluating CNN classification and autoencoder anomaly detection. A high overall accuracy alone is insufficient: class imbalance can hide poor performance on rare classes, so class-wise metrics and false-negative analysis are essential.

## 10. Advantages

1. **Multi-method analysis:** combines file fingerprinting, supervised image classification, and anomaly detection.
2. **Dataset integrity support:** SHA-256 can identify exact duplicates and detect content changes.
3. **Structured preprocessing:** uses a consistent image size and channel format.
4. **Class imbalance awareness:** CNN training uses class weights.
5. **Training controls:** checkpointing, early stopping, and learning-rate scheduling are included.
6. **Anomaly research:** the autoencoder explores detection of inputs that differ from benign training patterns.
7. **Reproducibility:** fixed random seeds and saved training/evaluation reports support repeatable experiments.
8. **Open-source availability:** the MIT-licensed code can be studied, modified, and reused under the license terms.

## 11. Applications

Potential educational and research applications include:

- learning how CNNs classify image representations of files;
- experimenting with malware-family image datasets;
- studying anomaly detection with autoencoders;
- detecting exact duplicate files in a research dataset;
- comparing supervised classification with unsupervised reconstruction-error methods;
- demonstrating data preprocessing, train/validation/test splitting, and model evaluation;
- building a controlled academic malware-analysis demonstration.

The project should not be used as the sole security control for personal computers, enterprise networks, or production systems.

## 12. Current limitations and improvements

The following are improvement opportunities identified from the published code and reports. They should be treated as future work until implemented and tested.

### 12.1 Complete the parallel orchestrator
Finish the main routine so hashing, CNN inference, and autoencoder inference are actually submitted to a thread pool, errors are captured independently, and a structured JSON report is produced. Add an integration test proving all three branches complete for the same input.

### 12.2 Make training and inference preprocessing identical
Define one shared preprocessing function or module and use it for both training and inference. The current autoencoder is trained from image files, whereas the detection helper converts raw file bytes. Confirm the input representation, dimensions, channels, and normalization match exactly.

### 12.3 Validate the meaning of the CNN output
The current CNN is a multi-class classifier over the directory classes. If benign-versus-malware detection is required, explicitly train and evaluate a binary model or add a documented decision layer based on validated outputs. Do not label the maximum malware-family score as a malware probability.

### 12.4 Improve dataset balance and leakage controls
- Review per-class counts and collect more examples for underrepresented families.
- Check exact and near-duplicate images before splitting.
- Split by original file/source where possible.
- Keep a final untouched test set.
- Document dataset source, licensing, and collection date.

### 12.5 Strengthen evaluation
Publish the final classification report, confusion matrix, precision, recall, F1-score, false-negative rate, and per-class sample counts. Compare against a simple baseline. Repeat evaluation across fixed seeds or independent splits where practical.

### 12.6 Improve anomaly threshold evaluation
Evaluate the threshold on a separate test set. Report false-positive and false-negative rates, ROC/PR curves where appropriate, and threshold sensitivity. Avoid selecting a threshold using the test set.

### 12.7 Improve reporting and usability
- Add structured JSON output with timestamp and model version.
- Add clear error handling for missing or incompatible model files.
- Record model and dataset version information.
- Add a Flask dashboard only after the inference pipeline is stable.
- Add automated tests and a simple continuous-integration workflow.

### 12.8 Security and safe handling
- Never execute uploaded samples.
- Keep malware research inside a disposable, isolated virtual machine or sandbox.
- Restrict file size and file types.
- Store uploads outside the public web root and delete them according to a clear retention policy.
- Do not expose secrets, private samples, or unlicensed datasets in GitHub.

## 13. Installation and execution

The repository README recommends Python 3.10 or 3.11.

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Run the preprocessing and dataset preparation scripts from the project root after placing authorized datasets in the documented local folders:

```powershell
python preprocessing/preprocess_images.py
python preprocessing/split_dataset.py
python preprocessing/hash_dataset.py
python models/cnn_model.py
python models/train_autoencoder.py
```

The CNN script discovers the split folder automatically in common locations or accepts a split-folder path as an argument. Confirm the actual local directory layout before running.

The parallel detection script expects trained model files and configuration files under `models/`. Review the current script before using it: the GitHub version's main routine is not yet a complete end-to-end orchestrator.

## 14. License and responsible publication

The repository contains the MIT License with copyright notice:

**Copyright (c) 2026 Thirukumaran**

The MIT License applies to the project code covered by the repository license. It does not grant rights to third-party datasets, malware samples, libraries, trademarks, or other content. Each external dataset must be checked against its own terms.

## 15. Conclusion

Virus Vision X demonstrates an academic workflow that brings together image preprocessing, CNN-based multi-class classification, autoencoder reconstruction-error analysis, and SHA-256 file fingerprinting. The published dataset report records 9,847 images, including 9,347 malware images and 500 benign images. The project contains separate training, validation, and test splits and code for generating model evaluation reports.

The author has reported a 94% CNN test accuracy in local experiments, but the public repository should include the corresponding evaluation artifacts before that result is treated as independently reproducible. The most important next engineering steps are to complete the parallel orchestration, align training and inference preprocessing, publish the final evaluation evidence, and strengthen leakage and anomaly-threshold testing.

Virus Vision X is therefore best presented as an educational research prototype and a foundation for further experimentation in AI-assisted malware analysis.

---

## 16. References within this repository

- [README and setup](../README.md)
- [System architecture](ARCHITECTURE.md)
- [CNN training implementation](../models/cnn_model.py)
- [Autoencoder training implementation](../models/train_autoencoder.py)
- [Parallel detection entry point](../models/parallel_detection.py)
- [SHA-256 dataset hashing](../preprocessing/hash_dataset.py)
- [Image preprocessing](../preprocessing/preprocess_images.py)
- [Dataset splitting](../preprocessing/split_dataset.py)
- [Dataset totals and split report](../reports/dataset_report.csv)
- [Malware-family and benign image counts](../reports/class_counts.csv)
- [MIT License](../LICENSE)
