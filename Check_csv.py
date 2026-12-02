
import csv

file_path = "Dataset/Password Strength Classifier.csv"

with open(file_path, "r", encoding="utf-8") as file:

    reader = csv.reader(file)

    header = next(reader)

    print("Expected number of columns:", len(header))
    print("Column names:", header)

    incorrect_rows = 0
    correct_rows = 0

    for line_number, row in enumerate(reader, start=2):

        if len(row) != len(header):

            incorrect_rows += 1

            print(
                f"Line {line_number}: "
                f"Expected {len(header)} fields, "
                f"found {len(row)}"
            )

        else:
            correct_rows += 1

    print("\n--- CSV Inspection Results ---")
    print("Correctly formatted rows:", correct_rows)
    print("Incorrectly formatted rows:", incorrect_rows)
