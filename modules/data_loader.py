"""
Data Loader Module
==================

Handles reading sales CSV files (single or multiple), normalizing
common column-name variations, validating required columns, and
combining multiple datasets into a single DataFrame.

All functions operate on copies of the data and never modify the
original uploaded dataset.
"""

from __future__ import annotations

import io
import os
from typing import Optional

import pandas as pd


# Canonical column names used throughout the application.
CANONICAL_COLUMNS = [
    "Order ID",
    "Order Date",
    "Product",
    "Quantity",
    "Price",
    "Sales",
    "City",
    "Customer ID",
    "Category",
]

# Minimum set of columns required for meaningful analysis.
REQUIRED_COLUMNS = ["Order Date", "Product", "Quantity", "Sales", "City"]

# Mapping of common variations (lowercased, stripped) -> canonical name.
COLUMN_ALIASES = {
    # Order ID
    "order id": "Order ID",
    "order_id": "Order ID",
    "orderid": "Order ID",
    "order number": "Order ID",
    "orderno": "Order ID",
    # Order Date
    "order date": "Order Date",
    "order_date": "Order Date",
    "orderdate": "Order Date",
    "date": "Order Date",
    # Product
    "product": "Product",
    "product name": "Product",
    "product_name": "Product",
    "productname": "Product",
    "item": "Product",
    # Quantity
    "quantity": "Quantity",
    "qty": "Quantity",
    "quantity sold": "Quantity",
    "units": "Quantity",
    # Price
    "price": "Price",
    "unit price": "Price",
    "unit_price": "Price",
    "unitprice": "Price",
    # Sales / Revenue / Amount
    "sales": "Sales",
    "revenue": "Sales",
    "amount": "Sales",
    "total": "Sales",
    "total amount": "Sales",
    "line total": "Sales",
    "line_total": "Sales",
    # City
    "city": "City",
    "location": "City",
    "town": "City",
    # Customer ID
    "customer id": "Customer ID",
    "customer_id": "Customer ID",
    "customerid": "Customer ID",
    "cust id": "Customer ID",
    "custid": "Customer ID",
    "client id": "Customer ID",
    # Category
    "category": "Category",
    "product category": "Category",
    "product_category": "Category",
    "item category": "Category",
}


def _normalize_column_name(name: str) -> str:
    """Return a cleaned, lowercase key used for alias matching."""
    return str(name).strip().lower().replace("_", " ").replace("-", " ")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Map common column-name variations to canonical names.

    Whitespace is stripped from column names. Unknown columns are kept
    unchanged (after stripping). Returns a new DataFrame; the input is
    not modified.

    Parameters
    ----------
    df : pandas.DataFrame
        Raw dataset with arbitrary column names.

    Returns
    -------
    pandas.DataFrame
        DataFrame with canonical column names where a mapping exists.
    """
    df = df.copy()
    new_columns = []
    for col in df.columns:
        key = _normalize_column_name(col)
        new_columns.append(COLUMN_ALIASES.get(key, str(col).strip()))
    df.columns = new_columns
    return df


def _read_csv_from_buffer(buffer, source_name: str = "uploaded file") -> pd.DataFrame:
    """
    Read a CSV file from a file-like object or path with robust error handling.

    Parameters
    ----------
    buffer : file-like object, str, or path-like
        The CSV source (e.g., an UploadedFile from Streamlit or a path).
    source_name : str
        Human-readable name used in error messages.

    Returns
    -------
    pandas.DataFrame

    Raises
    ------
    ValueError
        If the file is empty, cannot be parsed, or has no data rows.
    """
    try:
        df = pd.read_csv(buffer)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(
            f"The file '{source_name}' appears to be empty or contains no data."
        ) from exc
    except pd.errors.ParserError as exc:
        raise ValueError(
            f"The file '{source_name}' could not be parsed as a valid CSV. "
            f"Please check the file format and encoding."
        ) from exc
    except UnicodeDecodeError as exc:
        raise ValueError(
            f"The file '{source_name}' has an unsupported text encoding. "
            f"Please save it as UTF-8 CSV and try again."
        ) from exc
    except Exception as exc:  # pragma: no cover - defensive catch-all
        raise ValueError(
            f"Failed to read the file '{source_name}': {exc}"
        ) from exc

    if df is None or df.shape[0] == 0:
        raise ValueError(
            f"The file '{source_name}' contains no data rows."
        )
    if df.shape[1] == 0:
        raise ValueError(
            f"The file '{source_name}' contains no columns."
        )
    return df


def load_csv(file, source_name: Optional[str] = None) -> pd.DataFrame:
    """
    Load and normalize a single CSV file.

    Parameters
    ----------
    file : UploadedFile, file-like object, str, or path-like
        CSV source.
    source_name : str, optional
        Display name for error messages. Defaults to the file's name
        attribute when available.

    Returns
    -------
    pandas.DataFrame
        Normalized dataset ready for cleaning/analysis.

    Raises
    ------
    ValueError
        If the file is empty, corrupted, or missing required columns.
    """
    if source_name is None:
        source_name = getattr(file, "name", "uploaded file")

    df = _read_csv_from_buffer(file, source_name)
    df = normalize_columns(df)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"The file '{source_name}' is missing required column(s): "
            f"{', '.join(missing)}. Required columns are: "
            f"{', '.join(REQUIRED_COLUMNS)}."
        )
    return df


def load_multiple_csvs(files) -> tuple[pd.DataFrame, list[dict]]:
    """
    Load and combine multiple CSV files into one DataFrame.

    Each file is normalized independently before concatenation. Files
    that fail to load are recorded in the returned errors list and
    skipped so a single bad file does not abort the whole upload.

    Parameters
    ----------
    files : iterable of UploadedFile or file-like objects

    Returns
    -------
    tuple
        (combined_dataframe, errors)
        combined_dataframe : pandas.DataFrame or None if nothing loaded
        errors : list of dicts with keys 'file' and 'error'
    """
    frames = []
    errors = []
    loaded_names = []

    for file in files:
        name = getattr(file, "name", "uploaded file")
        try:
            df = load_csv(file, source_name=name)
            # Tag origin so users can trace rows back to their source file.
            df["_source_file"] = name
            frames.append(df)
            loaded_names.append(name)
        except ValueError as exc:
            errors.append({"file": name, "error": str(exc)})
        except Exception as exc:  # pragma: no cover - defensive catch-all
            errors.append({"file": name, "error": f"Unexpected error: {exc}"})

    if not frames:
        return None, errors

    combined = pd.concat(frames, ignore_index=True, sort=False)
    return combined, errors


def get_file_info(file) -> dict:
    """
    Return metadata about an uploaded file.

    Parameters
    ----------
    file : UploadedFile or file-like object

    Returns
    -------
    dict
        Keys: name, size (bytes), size_kb, rows, columns
    """
    name = getattr(file, "name", "unknown")
    size = getattr(file, "size", None)
    size_kb = round(size / 1024, 2) if size is not None else None
    return {
        "name": name,
        "size": size,
        "size_kb": size_kb,
        "rows": None,
        "columns": None,
    }


def update_file_info(info: dict, df: pd.DataFrame) -> dict:
    """Attach row/column counts to a file-info dict."""
    info = dict(info)
    info["rows"] = int(df.shape[0])
    info["columns"] = int(df.shape[1])
    return info


def sample_csv_bytes() -> bytes:
    """
    Generate the bytes of the bundled sample sales CSV.

    Returns
    -------
    bytes
        UTF-8 encoded CSV content.
    """
    csv_text = """Order ID,Order Date,Product,Quantity,Price,Sales,City,Customer ID,Category
ORD-1001,2024-01-05,Wireless Mouse,2,25.00,50.00,New York,CUS-001,Electronics
ORD-1002,2024-01-07,Bluetooth Speaker,1,45.00,45.00,Los Angeles,CUS-002,Electronics
ORD-1003,2024-01-10,Office Chair,1,120.00,120.00,New York,CUS-003,Furniture
ORD-1004,2024-01-12,Notebook,5,3.50,17.50,Chicago,CUS-004,Stationery
ORD-1005,2024-01-15,Desk Lamp,2,18.00,36.00,Los Angeles,CUS-005,Furniture
ORD-1006,2024-02-01,Wireless Mouse,3,25.00,75.00,Chicago,CUS-001,Electronics
ORD-1007,2024-02-03,Mechanical Keyboard,1,55.00,55.00,New York,CUS-006,Electronics
ORD-1008,2024-02-08,Office Chair,1,120.00,120.00,Houston,CUS-007,Furniture
ORD-1009,2024-02-14,Notebook,10,3.50,35.00,Chicago,CUS-008,Stationery
ORD-1010,2024-03-01,Bluetooth Speaker,2,45.00,90.00,Houston,CUS-002,Electronics
ORD-1011,2024-03-05,Desk Lamp,1,18.00,18.00,New York,CUS-009,Furniture
ORD-1012,2024-03-10,Wireless Mouse,1,25.00,25.00,Los Angeles,CUS-010,Electronics
ORD-1013,2024-03-15,Monitor,1,199.00,199.00,Chicago,CUS-011,Electronics
ORD-1014,2024-04-02,Office Chair,2,120.00,240.00,Houston,CUS-012,Furniture
ORD-1015,2024-04-08,Notebook,4,3.50,14.00,New York,CUS-013,Stationery
ORD-1016,2024-04-12,Bluetooth Speaker,1,45.00,45.00,Los Angeles,CUS-014,Electronics
ORD-1017,2024-05-01,Monitor,2,199.00,398.00,Chicago,CUS-015,Electronics
ORD-1018,2024-05-06,Desk Lamp,3,18.00,54.00,Houston,CUS-016,Furniture
ORD-1019,2024-05-11,Mechanical Keyboard,2,55.00,110.00,New York,CUS-017,Electronics
ORD-1020,2024-06-03,Office Chair,1,120.00,120.00,Los Angeles,CUS-018,Furniture
ORD-1021,2024-06-08,Wireless Mouse,4,25.00,100.00,Chicago,CUS-019,Electronics
ORD-1022,2024-06-15,Notebook,8,3.50,28.00,Houston,CUS-020,Stationery
ORD-1023,2024-07-02,Bluetooth Speaker,3,45.00,135.00,New York,CUS-021,Electronics
ORD-1024,2024-07-09,Monitor,1,199.00,199.00,Los Angeles,CUS-022,Electronics
ORD-1025,2024-08-01,Desk Lamp,2,18.00,36.00,Chicago,CUS-023,Furniture
ORD-1026,2024-08-14,Mechanical Keyboard,1,55.00,55.00,Houston,CUS-024,Electronics
ORD-1027,2024-09-01,Office Chair,2,120.00,240.00,New York,CUS-025,Furniture
ORD-1028,2024-09-10,Wireless Mouse,2,25.00,50.00,Los Angeles,CUS-026,Electronics
ORD-1029,2024-10-03,Notebook,6,3.50,21.00,Chicago,CUS-027,Stationery
ORD-1030,2024-10-18,Bluetooth Speaker,1,45.00,45.00,Houston,CUS-028,Electronics
ORD-1031,2024-11-05,Monitor,2,199.00,398.00,New York,CUS-029,Electronics
ORD-1032,2024-12-01,Office Chair,1,120.00,120.00,Los Angeles,CUS-030,Furniture
ORD-1033,2024-12-10,Desk Lamp,4,18.00,72.00,Chicago,CUS-031,Furniture
ORD-1034,2024-12-15,Mechanical Keyboard,1,55.00,55.00,New York,CUS-032,Electronics
ORD-1035,2024-12-20,Wireless Mouse,5,25.00,125.00,Los Angeles,CUS-033,Electronics
"""
    return csv_text.encode("utf-8")
