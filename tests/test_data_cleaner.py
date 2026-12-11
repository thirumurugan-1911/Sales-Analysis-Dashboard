"""
Unit tests for the data_cleaner module.
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

from modules import data_cleaner


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Order ID": [1, 2, 2, 3, 4],
            "Order Date": [
                "2024-01-01",
                "2024-01-02",
                "2024-01-02",
                "2024-01-03",
                "2024-01-04",
            ],
            "Product": ["Widget", "Widget", "Widget", "Gadget", "Widget"],
            "Quantity": [2, 1, 1, 3, None],
            "Sales": [50.0, 25.0, 25.0, 75.0, 10.0],
            "City": ["NY", "NY", "NY", "LA", "NY"],
        }
    )


def test_original_not_modified():
    df = _sample_df()
    original = df.copy()
    data_cleaner.clean_dataset(df)
    pd.testing.assert_frame_equal(df, original)


def test_detect_missing_values():
    df = _sample_df()
    missing = data_cleaner.detect_missing_values(df)
    assert missing["Quantity"] == 1
    assert missing["__total__"] == 1


def test_count_duplicates():
    df = _sample_df()
    assert data_cleaner.count_duplicates(df) == 1


def test_remove_duplicates():
    df = _sample_df()
    cleaned, removed = data_cleaner.remove_duplicates(df)
    assert removed == 1
    assert len(cleaned) == 4


def test_convert_numeric_columns():
    df = pd.DataFrame({"Quantity": ["2", "3", "bad"], "Sales": ["10.5", "20", "30"]})
    cleaned, info = data_cleaner.convert_numeric_columns(df)
    assert pd.api.types.is_numeric_dtype(cleaned["Quantity"])
    assert cleaned["Quantity"].isna().sum() == 1
    assert "Quantity" in info["converted"]


def test_convert_date_column():
    df = pd.DataFrame(
        {"Order Date": ["2024-01-01", "not-a-date", "2024-01-03"]}
    )
    cleaned, info = data_cleaner.convert_date_column(df)
    assert pd.api.types.is_datetime64_any_dtype(cleaned["Order Date"])
    assert info["invalid_count"] == 1


def test_handle_missing_drop_rows():
    df = _sample_df()
    cleaned, info = data_cleaner.handle_missing_values(
        df, strategy="drop_rows"
    )
    assert info["rows_removed"] == 1
    assert cleaned["Quantity"].notna().all()


def test_handle_missing_fill_numeric():
    df = _sample_df()
    cleaned, info = data_cleaner.handle_missing_values(
        df, strategy="fill_numeric", fill_value=0
    )
    assert info["cells_filled"] == 1
    assert cleaned["Quantity"].iloc[-1] == 0


def test_clean_dataset_pipeline():
    df = _sample_df()
    cleaned, report = data_cleaner.clean_dataset(df)
    assert "steps" in report
    assert "summary" in report
    assert report["summary"]["after_rows"] <= len(df)
    assert pd.api.types.is_datetime64_any_dtype(cleaned["Order Date"])
    assert pd.api.types.is_numeric_dtype(cleaned["Quantity"])
