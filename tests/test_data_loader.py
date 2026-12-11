"""
Unit tests for the data_loader module.
"""
import io
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

from modules.data_loader import (
    load_csv,
    load_multiple_csvs,
    normalize_columns,
    sample_csv_bytes,
)


def test_normalize_columns_maps_aliases():
    df = pd.DataFrame(
        {
            "Date": ["2024-01-01"],
            "Product Name": ["Widget"],
            "Qty": [2],
            "Revenue": [50.0],
            "Location": ["NY"],
        }
    )
    normalized = normalize_columns(df)
    assert list(normalized.columns) == [
        "Order Date",
        "Product",
        "Quantity",
        "Sales",
        "City",
    ]


def test_normalize_columns_trims_whitespace():
    df = pd.DataFrame({"  Order ID  ": [1], "Order Date": ["2024-01-01"]})
    normalized = normalize_columns(df)
    assert "Order ID" in normalized.columns


def test_load_csv_valid():
    csv_text = "Order ID,Order Date,Product,Quantity,Sales,City\n1,2024-01-01,Widget,2,50.0,NY\n"
    df = load_csv(io.BytesIO(csv_text.encode("utf-8")), source_name="test.csv")
    assert len(df) == 1
    assert "Order Date" in df.columns


def test_load_csv_empty_raises():
    try:
        load_csv(io.BytesIO(b""), source_name="empty.csv")
        assert False, "Expected ValueError for empty CSV"
    except ValueError:
        pass


def test_load_csv_missing_columns_raises():
    csv_text = "Foo,Bar\n1,2\n"
    try:
        load_csv(io.BytesIO(csv_text.encode("utf-8")), source_name="bad.csv")
        assert False, "Expected ValueError for missing columns"
    except ValueError as exc:
        assert "missing required column" in str(exc).lower()


def test_load_multiple_csvs_combines():
    csv1 = "Order ID,Order Date,Product,Quantity,Sales,City\n1,2024-01-01,Widget,2,50.0,NY\n"
    csv2 = "Order ID,Order Date,Product,Quantity,Sales,City\n2,2024-01-02,Gadget,1,30.0,LA\n"
    combined, errors = load_multiple_csvs(
        [io.BytesIO(csv1.encode("utf-8")), io.BytesIO(csv2.encode("utf-8"))]
    )
    assert combined is not None
    assert len(combined) == 2
    assert errors == []


def test_load_multiple_csvs_skips_bad_file():
    csv1 = "Order ID,Order Date,Product,Quantity,Sales,City\n1,2024-01-01,Widget,2,50.0,NY\n"
    bad = "not,a,valid,sales,csv\n"
    combined, errors = load_multiple_csvs(
        [io.BytesIO(csv1.encode("utf-8")), io.BytesIO(bad.encode("utf-8"))]
    )
    assert combined is not None
    assert len(combined) == 1
    assert len(errors) == 1


def test_sample_csv_bytes():
    data = sample_csv_bytes()
    assert isinstance(data, bytes)
    df = pd.read_csv(io.BytesIO(data))
    assert len(df) > 0
    assert "Sales" in df.columns
