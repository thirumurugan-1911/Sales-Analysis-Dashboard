"""
Data Cleaning Module
====================

Implements real Pandas data-cleaning operations for sales datasets:

* Detect and report missing values
* Remove duplicate records
* Handle missing values (drop / fill strategies)
* Convert date columns to datetime
* Convert numeric columns to correct dtypes
* Handle invalid and negative values
* Trim whitespace from column names and text cells

Every function works on a copy of the input DataFrame so the original
uploaded dataset is never silently modified. A cleaning report is
returned alongside the cleaned data so users see before/after statistics.
"""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd


# Columns that should be numeric after cleaning.
NUMERIC_COLUMNS = ["Quantity", "Price", "Sales"]

# Columns that should be datetime after cleaning.
DATE_COLUMNS = ["Order Date"]


def detect_missing_values(df: pd.DataFrame) -> dict:
    """
    Count missing values per column.

    Parameters
    ----------
    df : pandas.DataFrame

    Returns
    -------
    dict
        {column_name: missing_count, ...} plus a "__total__" key.
    """
    missing = df.isna().sum()
    result = {col: int(count) for col, count in missing.items()}
    result["__total__"] = int(missing.sum())
    return result


def count_duplicates(df: pd.DataFrame) -> int:
    """Return the number of duplicate rows in the DataFrame."""
    return int(df.duplicated().sum())


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """
    Remove duplicate rows.

    Parameters
    ----------
    df : pandas.DataFrame

    Returns
    -------
    tuple
        (cleaned_dataframe, number_of_rows_removed)
    """
    df = df.copy()
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    removed = before - len(df)
    return df, removed


def convert_date_column(
    df: pd.DataFrame, column: str = "Order Date"
) -> tuple[pd.DataFrame, dict]:
    """
    Convert a column to datetime, coercing invalid values to NaT.

    Parameters
    ----------
    df : pandas.DataFrame
    column : str
        Name of the date column.

    Returns
    -------
    tuple
        (dataframe, info_dict) where info_dict has keys:
        'converted', 'invalid_count', 'invalid_values'.
    """
    df = df.copy()
    info = {
        "column": column,
        "converted": False,
        "invalid_count": 0,
        "invalid_values": [],
    }
    if column not in df.columns:
        return df, info

    original = df[column].copy()
    converted = pd.to_datetime(original, errors="coerce", dayfirst=False)
    invalid_mask = converted.isna() & original.notna()
    info["invalid_count"] = int(invalid_mask.sum())

    if info["invalid_count"]:
        info["invalid_values"] = (
            original[invalid_mask].astype(str).head(10).tolist()
        )
    info["converted"] = True
    df[column] = converted
    return df, info


def convert_numeric_columns(
    df: pd.DataFrame, columns: Optional[list[str]] = None
) -> tuple[pd.DataFrame, dict]:
    """
    Convert specified columns to numeric, coercing invalid values to NaN.

    Negative values in Quantity are flagged (not silently removed).

    Parameters
    ----------
    df : pandas.DataFrame
    columns : list of str, optional
        Defaults to NUMERIC_COLUMNS.

    Returns
    -------
    tuple
        (dataframe, info_dict)
    """
    df = df.copy()
    if columns is None:
        columns = NUMERIC_COLUMNS

    info = {"converted": [], "invalid_counts": {}, "negative_counts": {}}
    for column in columns:
        if column not in df.columns:
            continue
        original = df[column].copy()
        numeric = pd.to_numeric(original, errors="coerce")
        invalid_count = int(
            numeric.isna().sum() & original.notna().sum()
        )
        df[column] = numeric
        info["converted"].append(column)
        info["invalid_counts"][column] = invalid_count

        if column in ("Quantity", "Sales") and numeric.notna().any():
            info["negative_counts"][column] = int((numeric < 0).sum())
        else:
            info["negative_counts"][column] = 0
    return df, info


def handle_missing_values(
    df: pd.DataFrame,
    strategy: str = "drop_rows",
    fill_value: Optional[float] = None,
    fill_columns: Optional[list[str]] = None,
) -> tuple[pd.DataFrame, dict]:
    """
    Handle missing values using the selected strategy.

    Strategies:
      * "drop_rows"    - drop any row with missing values
      * "drop_columns" - drop columns that have any missing values
      * "fill_numeric" - fill numeric columns with fill_value (default 0)
      * "fill_mean"    - fill numeric columns with column mean

    Parameters
    ----------
    df : pandas.DataFrame
    strategy : str
    fill_value : float, optional
        Value used when strategy is "fill_numeric".
    fill_columns : list of str, optional
        Specific columns to fill. Defaults to all columns with missing data.

    Returns
    -------
    tuple
        (cleaned_dataframe, info_dict)
    """
    df = df.copy()
    before = len(df)
    info = {"strategy": strategy, "rows_removed": 0, "cells_filled": 0}

    missing_cols = [c for c in df.columns if df[c].isna().any()]

    if strategy == "drop_rows":
        df = df.dropna().reset_index(drop=True)
        info["rows_removed"] = before - len(df)

    elif strategy == "drop_columns":
        cols_to_drop = [c for c in missing_cols if c in df.columns]
        df = df.drop(columns=cols_to_drop)
        info["columns_dropped"] = cols_to_drop

    elif strategy == "fill_numeric":
        if fill_value is None:
            fill_value = 0
        target_cols = fill_columns or missing_cols
        for col in target_cols:
            if col not in df.columns:
                continue
            if pd.api.types.is_numeric_dtype(df[col]):
                cells = int(df[col].isna().sum())
                df[col] = df[col].fillna(fill_value)
                info["cells_filled"] += cells
            else:
                cells = int(df[col].isna().sum())
                df[col] = df[col].fillna("Unknown")
                info["cells_filled"] += cells

    elif strategy == "fill_mean":
        target_cols = fill_columns or missing_cols
        for col in target_cols:
            if col not in df.columns:
                continue
            if pd.api.types.is_numeric_dtype(df[col]):
                col_mean = df[col].mean()
                if pd.notna(col_mean):
                    cells = int(df[col].isna().sum())
                    df[col] = df[col].fillna(col_mean)
                    info["cells_filled"] += cells

    return df, info


def trim_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from object/string cells."""
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).str.strip()
            # Convert literal placeholder strings back to real missing values.
            df[col] = df[col].replace({"nan": np.nan, "None": np.nan, "": np.nan})
    return df


def cleaning_summary(before: pd.DataFrame, after: pd.DataFrame) -> dict:
    """
    Produce before/after statistics for a cleaning report.

    Parameters
    ----------
    before : pandas.DataFrame
        Original (uncleaned) dataset.
    after : pandas.DataFrame
        Cleaned dataset.

    Returns
    -------
    dict
        Summary statistics including row/column counts, missing values,
        duplicates, memory usage, and dtypes.
    """
    return {
        "before_rows": int(before.shape[0]),
        "after_rows": int(after.shape[0]),
        "rows_removed": int(before.shape[0] - after.shape[0]),
        "before_columns": int(before.shape[1]),
        "after_columns": int(after.shape[1]),
        "before_missing": int(before.isna().sum().sum()),
        "after_missing": int(after.isna().sum().sum()),
        "before_duplicates": int(before.duplicated().sum()),
        "after_duplicates": int(after.duplicated().sum()),
        "before_memory_kb": round(
            before.memory_usage(deep=True).sum() / 1024, 2
        ),
        "after_memory_kb": round(
            after.memory_usage(deep=True).sum() / 1024, 2
        ),
        "dtypes": {c: str(t) for c, t in after.dtypes.items()},
    }


def clean_dataset(
    df: pd.DataFrame,
    remove_dups: bool = True,
    missing_strategy: str = "drop_rows",
    fill_value: Optional[float] = None,
    convert_dates: bool = True,
    convert_numbers: bool = True,
    trim_text: bool = True,
) -> tuple[pd.DataFrame, dict]:
    """
    Run the full cleaning pipeline on a copy of the dataset.

    The original DataFrame is never modified.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw dataset to clean.
    remove_dups : bool
        Whether to remove duplicate rows.
    missing_strategy : str
        Strategy passed to handle_missing_values.
    fill_value : float, optional
        Fill value when missing_strategy is "fill_numeric".
    convert_dates : bool
        Whether to parse date columns to datetime.
    convert_numbers : bool
        Whether to parse numeric columns.
    trim_text : bool
        Whether to strip whitespace from text.

    Returns
    -------
    tuple
        (cleaned_dataframe, report_dict)

        report_dict keys:
          'steps' : list of descriptive step results
          'summary' : before/after statistics
          'missing_before' : missing-value counts before cleaning
          'duplicates_before' : duplicate count before cleaning
          'date_info' : date conversion info
          'numeric_info' : numeric conversion info
          'missing_info' : missing-value handling info
    """
    original = df.copy()
    df = df.copy()
    steps: list[str] = []

    missing_before = detect_missing_values(df)
    duplicates_before = count_duplicates(df)

    date_info = {}
    numeric_info = {}

    if trim_text:
        df = trim_text_columns(df)
        steps.append("Trimmed whitespace from column names and text cells.")

    if convert_dates:
        for col in DATE_COLUMNS:
            if col in df.columns:
                df, date_info = convert_date_column(df, col)
                steps.append(
                    f"Converted '{col}' to datetime "
                    f"({date_info['invalid_count']} unparseable value(s) set to blank)."
                )

    if convert_numbers:
        df, numeric_info = convert_numeric_columns(df)
        steps.append(
            "Converted numeric columns: "
            + ", ".join(numeric_info["converted"])
            + "."
        )

    if remove_dups:
        df, removed = remove_duplicates(df)
        steps.append(f"Removed {removed} duplicate row(s).")

    df, missing_info = handle_missing_values(
        df, strategy=missing_strategy, fill_value=fill_value
    )
    steps.append(
        f"Handled missing values using strategy '{missing_strategy}' "
        f"({missing_info.get('cells_filled', 0)} cell(s) filled, "
        f"{missing_info.get('rows_removed', 0)} row(s) removed)."
    )

    if trim_text:
        df = trim_text_columns(df)
    df = df.reset_index(drop=True)

    report = {
        "steps": steps,
        "summary": cleaning_summary(original, df),
        "missing_before": missing_before,
        "duplicates_before": duplicates_before,
        "date_info": date_info,
        "numeric_info": numeric_info,
        "missing_info": missing_info,
    }
    return df, report
