
#PasswordGuard AI Feature Extraction

import re
import pandas as pd
from pathlib import Path


# 1. DETECT REPEATED CHARACTERS
def detect_repeated_characters(password):

    return int(
        len(set(password)) < len(password)
    )


# 2. DETECT SEQUENTIAL PATTERNS
def detect_sequential_patterns(password):

    sequences = [
        "123", "234", "345", "456", "567",
        "678", "789", "890",
        "abc", "bcd", "cde", "def", "efg",
        "fgh", "ghi", "hij", "ijk",
        "qwe", "wer", "ert", "rty",
        "tyu", "yui", "uio", "iop"
    ]

    password = password.lower()

    return int(any(
        sequence in password
        for sequence in sequences
    ))


# 3. DETECT COMMON PASSWORD PATTERNS
def detect_common_patterns(password):

    patterns = [
        r"password",
        r"admin",
        r"welcome",
        r"qwerty",
        r"letmein",
        r"123456"
    ]

    password = password.lower()

    return int(any(
        re.search(pattern, password)
        for pattern in patterns
    ))


# 4. EXTRACT PASSWORD FEATURES
def extract_features(password):

    features = {

        # Password length
        "length": len(password),

        # Character counts
        "uppercase_count": sum(c.isupper() for c in password),
        "lowercase_count": sum(c.islower() for c in password),
        "digit_count": sum(c.isdigit() for c in password),
        "special_count": sum(
            not c.isalnum() and not c.isspace()
            for c in password
        ),

        # Character presence
        "has_uppercase": int(any(c.isupper() for c in password)),
        "has_lowercase": int(any(c.islower() for c in password)),
        "has_digits": int(any(c.isdigit() for c in password)),
        "has_special": int(any(
            not c.isalnum() and not c.isspace()
            for c in password
        )),

        # Consecutive repeated characters
        "has_repeated_char": int(any(
            password[i] == password[i + 1]
            for i in range(len(password) - 1)
        )),

        # Additional vulnerability features
        "has_repeated_chars": detect_repeated_characters(password),
        "has_sequential_pattern": detect_sequential_patterns(password),
        "has_common_pattern": detect_common_patterns(password)
    }

    return features


# 5. PROCESS A DATASET
def process_dataset(file_path):

    # Load cleaned dataset
    data = pd.read_csv(file_path)

    print("\nDataset loaded successfully!")
    print("Original records:", len(data))

    # Check for password column
    if "password" not in data.columns:
        raise ValueError("Dataset must contain a password column.")

    # Remove records with missing passwords
    data = data.dropna(subset=["password"]).copy()

    # Convert passwords to strings
    data["password"] = data["password"].astype(str)

    # Extract features from every password
    extracted_features = data["password"].apply(
        extract_features
    )

    # Convert extracted features into a DataFrame
    features_df = pd.DataFrame(
        extracted_features.tolist()
    )

    # Preserve strength labels for machine learning
    if "strength" in data.columns:
        features_df["strength"] = data["strength"].values

    print("\nFeature extraction completed!")
    print("Total passwords processed:", len(features_df))
    print("Total features:", len(features_df.columns))

    return features_df


# 6. MAIN PROGRAM
if __name__ == "__main__":

    # Project directory
    BASE_DIR = Path(__file__).resolve().parent

    # Locate processed dataset
    file_path = (
        BASE_DIR
        / "Dataset"
        / "Processed"
        / "Password Strength Classifier_cleaned.csv"
    )

    # Process dataset
    results = process_dataset(file_path)

    # Save extracted features
    output_path = (
        BASE_DIR
        / "Dataset"
        / "Processed"
        / "Password Strength Classifier_features.csv"
    )

    results.to_csv(output_path, index=False)

    print("\nFeature dataset saved successfully!")
    print(output_path)

    # Display first five records
    print("\nFirst 5 extracted records:")
    print(results.head())

    print("\nFeature extraction process completed!")
