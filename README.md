# PasswordGuard AI
### Intelligent Password Security Analysis Using Machine Learning

## Project Overview

PasswordGuard AI is a machine learning-based password security analysis application designed to help users identify weak passwords, recognize predictable patterns, and improve their password security.

The project combines supervised machine learning classification with rule-based vulnerability detection to evaluate password characteristics beyond basic complexity requirements.

The system provides three primary results:

- **Password Strength:** Classifies passwords as Weak, Medium, or Strong.
- **Vulnerability Detection:** Identifies common passwords, repeated sequences, keyboard patterns, and predictable structures.
- **Recommendations:** Provides suggestions based on detected weaknesses.

## Problem Statement

Many password-strength systems evaluate passwords based on length, uppercase letters, lowercase letters, numbers, and special characters. However, passwords can contain all these characteristics and still be predictable.

For example, `P@ssw0rd123!` contains multiple character types but follows a recognizable password pattern.

PasswordGuard AI addresses this problem by combining machine learning predictions with additional security checks to provide more meaningful password feedback.

## Project Objectives

1. **Develop a Password Analysis System:** Evaluate password strength using machine learning.
2. **Implement Feature Extraction:** Convert password characteristics into numerical data.
3. **Train Classification Models:** Implement Decision Tree and Random Forest algorithms.
4. **Detect Vulnerabilities:** Identify common passwords and predictable patterns.
5. **Generate Recommendations:** Provide feedback to help users improve password security.
6. **Develop a Web Interface:** Make password analysis accessible through a user-friendly application.

## Key Features

- **Password Strength Classification:** Assigns Weak, Medium, or Strong classifications.
- **Machine Learning Analysis:** Uses Decision Tree and Random Forest classifiers.
- **Common Password Detection:** Identifies passwords found in common-password data.
- **Pattern Recognition:** Detects repeated characters, keyboard patterns, and numerical sequences.
- **Security Recommendations:** Provides feedback based on identified vulnerabilities.

## How It Works

PasswordGuard AI follows a processing pipeline that connects the frontend, Python backend, machine learning models, and vulnerability detection.

1. **User Input:** The user enters a password sample through the web interface.
2. **Feature Extraction:** Python converts the password into 13 numerical features.
3. **Model Prediction:** Trained machine learning classifiers evaluate the extracted features.
4. **Vulnerability Detection:** Rule-based checks identify common passwords and predictable patterns.
5. **Result Processing:** Findings are used to adjust or interpret the classification.
6. **User Feedback:** The system displays the strength level, vulnerabilities, and recommendations.

### System Workflow

```text
User Input
    |
    v
Web Interface (HTML, CSS, JavaScript)
    |
    v
Feature Extraction (Python)
    |
    v
Machine Learning Models
    |
    +---- Decision Tree
    |
    +---- Random Forest
    |
    v
Vulnerability Detection
    |
    v
Strength Classification
    |
    v
Recommendations and Feedback
```

## Machine Learning Implementation

PasswordGuard AI uses supervised machine learning to classify password strength based on extracted numerical features.

### Feature Extraction

The system converts password samples into 13 numerical features, including:

- Password length.
- Uppercase character count.
- Lowercase character count.
- Numerical digit count.
- Special character count.
- Character-type indicators.
- Additional character and repetition characteristics.

### Classification Models

**Decision Tree:** Uses a tree-like structure of learned decision rules to classify password characteristics.

**Random Forest:** Combines multiple decision trees to generate classification predictions.

Both models are trained using prepared password datasets and saved with Joblib so they can be loaded by the application without retraining.

## Dataset Preparation

The project uses password-strength classification data and common-password data.

The data preparation process includes:

1. **Loading:** Importing the password datasets.
2. **Inspection:** Examining rows, columns, and data types.
3. **Cleaning:** Identifying missing values and incorrectly formatted records.
4. **Duplicate Removal:** Removing duplicate records where appropriate.
5. **Preprocessing:** Preparing structured data for feature extraction and model training.

The model evaluation uses:

| Dataset Partition | Examples |
|---|---:|
| Training | 32,000 |
| Testing | 8,000 |
| **Total** | **40,000** |

## Model Evaluation

The reported model evaluation results are:

| Model | Accuracy |
|---|---:|
| Decision Tree | 99.99% |
| Random Forest | 100.00% |
| Majority-Class Baseline | 74.33% |

The Decision Tree achieved 99.99% reported accuracy, and the Random Forest achieved 100% reported accuracy on the held-out test dataset.

Further evaluation using independent password examples, precision, recall, F1-scores, and cross-validation would help determine how well the models generalize to real-world passwords.

## Example Password Analysis

| Password Sample | Result | Finding |
|---|---|---|
| `password123` | Weak | Common-password match |
| `abababababababab` | Weak | Repeated sequence |
| `qwertyuiop123456` | Weak | Keyboard and sequence pattern |
| `mQ7!bR2@vT9#zK6%p` | Strong | No listed patterns found |

These examples demonstrate how a password can be relatively long or contain multiple character types while still having predictable patterns.

A Strong result does not guarantee that a password is secure or has never been compromised.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and machine learning |
| Flask | Web application framework |
| HTML | Webpage structure |
| CSS | Interface styling |
| JavaScript | Frontend interaction |
| Pandas | Dataset processing |
| Scikit-learn | Machine learning algorithms |
| Joblib | Model serialization and loading |

## Project Structure

```text
PasswordAIGenerated/
│
├── Dataset/
│   └── Processed/
│
├── trained_models/
│
├── Static/
│   ├── script.js
│   └── style.css
│
├── templates/
│   └── index.html
│
├── app.py
├── data_processing.py
├── dataset_analysis.py
├── feature_extraction.py
├── password_patterns.py
├── train_decision_tree.py
├── train_random_forest.py
├── vulnerability_detection.py
│
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10 or newer
- pip
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/cacameron/PasswordAIGenerated.git
cd PasswordAIGenerated
```

### 2. Create a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install Flask pandas scikit-learn==1.7.2 joblib
```

### 4. Process the Datasets

```bash
python data_processing.py
python feature_extraction.py
python dataset_analysis.py
```

### 5. Train the Models

```bash
python train_decision_tree.py
python train_random_forest.py
```

### 6. Run the Application

```bash
python app.py
```

Open the local development address displayed in the terminal to access the application.

## Future Improvements

- **Improved Evaluation:** Test models using independent password datasets and additional performance metrics.
- **Advanced Vulnerability Detection:** Identify additional predictable password structures.
- **Enhanced Recommendations:** Provide more specific suggestions based on detected weaknesses.
- **Educational Applications:** Expand the project into a cybersecurity awareness and password education tool.

## Limitations

- Model predictions depend on the quality and diversity of training data.
- Rule-based detection only identifies patterns implemented in the system.
- Reported accuracy requires further independent validation.
- The application does not currently establish whether a password has appeared in a data breach.
- A Strong classification does not guarantee password security.

For privacy, submitted passwords should not be stored in application logs or persistent databases.

## Authors

**Caitlyn Cameron & Marisa Littleton**

Computer Science Project | CINF 401

**Project Focus:** Artificial Intelligence, Machine Learning, and Cybersecurity

**Project Name:** PasswordGuard AI
