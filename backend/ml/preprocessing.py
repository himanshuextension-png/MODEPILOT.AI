
import pandas as pd


def clean_dataset(dataframe: pd.DataFrame):
    """Clean missing values and duplicate records."""

    if dataframe.empty:
        raise ValueError("Dataset is empty.")

    original_rows = len(dataframe)

    # Remove duplicate rows
    dataframe = dataframe.drop_duplicates().copy()

    removed_duplicates = original_rows - len(dataframe)

    # Identify column types
    numerical_columns = dataframe.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = dataframe.select_dtypes(
        exclude="number"
    ).columns.tolist()

    # Fill numerical missing values with median
    for column in numerical_columns:
        median_value = dataframe[column].median()

        if pd.notna(median_value):
            dataframe[column] = dataframe[column].fillna(
                median_value
            )

    # Fill categorical missing values with mode
    for column in categorical_columns:
        mode_values = dataframe[column].mode(dropna=True)

        if not mode_values.empty:
            dataframe[column] = dataframe[column].fillna(
                mode_values.iloc[0]
            )

    # Final missing-value report
    remaining_missing = {
        column: int(count)
        for column, count in dataframe.isnull().sum().items()
    }

    return dataframe, {
        "original_rows": original_rows,
        "cleaned_rows": len(dataframe),
        "duplicates_removed": removed_duplicates,
        "numerical_columns": numerical_columns,
        "categorical_columns": categorical_columns,
        "remaining_missing_values": remaining_missing
    }
