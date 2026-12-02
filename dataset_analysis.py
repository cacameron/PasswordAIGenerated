
"""
PasswordGuard AI
Dataset Analysis

Analyzes the processed password dataset before
machine learning model training.
"""

import pandas as pd
from pathlib import Path


# 1. LOCATE THE DATASET
BASE_DIR = Path(__file__).resolve().parent

file_path = (
    BASE_DIR
    / "Dataset"
    / "Processed"
    / "Password Strength Classifier_features.csv"
)


# 2. LOAD THE DATASET
def load_dataset(file_path):

    data = pd.read_csv(file_path)

    print("\nDataset loaded successfully!")
    print("Total rows:", len(data))
    print("Total columns:", len(data.columns))

    return data

# 3. INSPECT THE DATASET
def inspect_dataset(data):
    print("DATASET INSPECTION")

    # Column names
    print("\nColumn Names:")
    print(data.columns.tolist())

    # Data types
    print("\nData Types:")
    print(data.dtypes)

    # Dataset dimensions
    print("\nDataset Shape:")
    print(data.shape)

    # First five records
    print("\nFirst 5 Records:")
    print(data.head())


# 4. CHECK MISSING VALUES
def check_missing_values(data):

    print("MISSING VALUE ANALYSIS")

    missing_values = data.isnull().sum()

    print(missing_values)

    print("\nTotal Missing Values:", missing_values.sum())


# 5. CHECK DUPLICATES
def check_duplicates(data):

    print("DUPLICATE ANALYSIS")

    duplicates = data.duplicated().sum()

    print("Duplicate rows:", duplicates)


# 6. ANALYZE PASSWORD STRENGTH DISTRIBUTION
def analyze_strength(data):
    print("PASSWORD STRENGTH DISTRIBUTION")

    if "strength" not in data.columns:
        print("Strength column not found!")
        return

    # Count passwords in each strength category
    strength_counts = data["strength"].value_counts().sort_index()

    print("\nStrength Counts:")
    print(strength_counts)

    # Calculate percentages
    strength_percentages = (
        data["strength"]
        .value_counts(normalize=True)
        .sort_index() * 100
    )

    print("\nStrength Percentages:")
    print(strength_percentages.round(2))

    # Check which strength labels exist
    print("\nStrength Categories:")
    print(sorted(data["strength"].dropna().unique()))


# 7. ANALYZE FEATURE STATISTICS
def analyze_features(data):

    print("FEATURE STATISTICS")

    # Exclude strength because it is the target label
    feature_columns = data.drop(columns=["strength"], errors="ignore")

    print(feature_columns.describe())

# 8. ANALYZE RELATIONSHIP BETWEEN FEATURES AND STRENGTH
def analyze_feature_relationships(data):

    print("\nFEATURE RELATIONSHIP ANALYSIS")

    # Exclude password and strength from the feature data
    feature_columns = data.drop(
        columns=["password", "strength"],
        errors="ignore"
    )

    # Calculate correlations between numerical features and strength
    correlations = feature_columns.corrwith(data["strength"])

    print("\nFeature Correlations with Password Strength:")
    print(correlations.sort_values(ascending=False).round(3))

    # Compare average feature values across strength categories
    print("\nAverage Feature Values by Strength:")
    print(data.groupby("strength")[feature_columns.columns].mean().round(2))

    # 9. CHECK FOR CONFLICTING FEATURE PROFILES
def analyze_duplicate_profiles(data):

    print("\nDUPLICATE FEATURE PROFILE ANALYSIS")

    # Exclude the strength label to identify identical feature combinations
    feature_columns = data.drop(columns=["strength"])

    # Group records with identical feature combinations
    profiles = data.groupby(
        list(feature_columns.columns)
    )["strength"].agg(["size", "nunique"])

    print("Total unique feature profiles:", len(profiles))

    # Find feature profiles associated with multiple strength labels
    conflicting_profiles = profiles[profiles["nunique"] > 1]

    print("Profiles with conflicting strength labels:",
          len(conflicting_profiles))

    print("\nMost Common Feature Profiles:")
    print(profiles.sort_values("size", ascending=False).head(10))

    print("\nConflicting Profiles:")
    print(conflicting_profiles.head(10))

# 10. MAIN PROGRAM
if __name__ == "__main__":

    print("PASSWORDGUARD AI - DATASET ANALYSIS")
  
    # Load dataset
    data = load_dataset(file_path)

    # Inspect dataset
    inspect_dataset(data)

    # Check missing values
    check_missing_values(data)

    # Check duplicates
    check_duplicates(data)

    # Analyze strength distribution
    analyze_strength(data)

    # Analyze extracted features
    analyze_features(data)

    # Analyze relationships between features and strength
    analyze_feature_relationships(data)

    # Check for conflicting feature profiles
    analyze_duplicate_profiles(data)
   
    print("DATASET ANALYSIS COMPLETED!")
  
