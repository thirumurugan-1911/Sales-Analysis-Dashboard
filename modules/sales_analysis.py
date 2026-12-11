"""
Sales Analysis Module
=====================

Computes all business analyses from a cleaned sales DataFrame:

* Monthly revenue trend, highest and lowest sales months
* Product performance (top 10, revenue, quantity, best/lowest)
* City-wise revenue and order counts
* Order-level KPIs (total orders, average order value, quantity)

All calculations use actual dataset values. Empty inputs return safe,
empty structures rather than raising exceptions.
"""

from __future__ import annotations

from typing import Optional

import pandas as pd


def _ensure_datetime(df: pd.DataFrame, column: str = "Order Date") -> pd.DataFrame:
    """Return a copy with the date column parsed as datetime (if present)."""
    df = df.copy()
    if column in df.columns and not pd.api.types.is_datetime64_any_dtype(
        df[column]
    ):
        df[column] = pd.to_datetime(df[column], errors="coerce")
    return df


def monthly_sales_analysis(df: pd.DataFrame) -> dict:
    """
    Calculate monthly revenue and identify best/worst months.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned sales data containing 'Order Date' and 'Sales'.

    Returns
    -------
    dict
        Keys:
          'monthly_revenue' : Series (Period index -> revenue)
          'monthly_orders'  : Series (Period index -> order count)
          'highest_month'   : str or None
          'lowest_month'    : str or None
          'highest_revenue' : float
          'lowest_revenue'  : float
          'total_months'    : int
    """
    result = {
        "monthly_revenue": pd.Series(dtype=float),
        "monthly_orders": pd.Series(dtype=int),
        "highest_month": None,
        "lowest_month": None,
        "highest_revenue": 0.0,
        "lowest_revenue": 0.0,
        "total_months": 0,
    }

    if df.empty or "Sales" not in df.columns or "Order Date" not in df.columns:
        return result

    df = _ensure_datetime(df)
    df = df.dropna(subset=["Order Date"])
    if df.empty:
        return result

    df = df.copy()
    df["_month"] = df["Order Date"].dt.to_period("M")
    monthly_revenue = df.groupby("_month")["Sales"].sum().sort_index()
    monthly_orders = df.groupby("_month")["Order ID"].nunique() if "Order ID" in df.columns else df.groupby("_month")["Sales"].count()

    result["monthly_revenue"] = monthly_revenue
    result["monthly_orders"] = monthly_orders.astype(int)
    result["total_months"] = int(len(monthly_revenue))

    if not monthly_revenue.empty:
        highest_month = monthly_revenue.idxmax()
        lowest_month = monthly_revenue.idxmin()
        result["highest_month"] = str(highest_month)
        result["lowest_month"] = str(lowest_month)
        result["highest_revenue"] = float(monthly_revenue.max())
        result["lowest_revenue"] = float(monthly_revenue.min())

    return result


def product_analysis(df: pd.DataFrame) -> dict:
    """
    Analyze product-wise revenue and quantity sold.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned sales data.

    Returns
    -------
    dict
        Keys:
          'product_revenue' : Series (product -> revenue), sorted desc
          'product_quantity': Series (product -> quantity), sorted desc
          'product_orders'  : Series (product -> order count), sorted desc
          'top_products'    : DataFrame of top 10 products
          'best_product'    : str or None
          'best_revenue'    : float
          'lowest_product'  : str or None
          'lowest_revenue'  : float
          'total_products'  : int
    """
    empty_result = {
        "product_revenue": pd.Series(dtype=float),
        "product_quantity": pd.Series(dtype=float),
        "product_orders": pd.Series(dtype=int),
        "top_products": pd.DataFrame(),
        "best_product": None,
        "best_revenue": 0.0,
        "lowest_product": None,
        "lowest_revenue": 0.0,
        "total_products": 0,
    }

    if df.empty or "Product" not in df.columns or "Sales" not in df.columns:
        return empty_result

    df = df.copy()
    revenue = df.groupby("Product")["Sales"].sum().sort_values(ascending=False)

    if "Quantity" in df.columns:
        quantity = df.groupby("Product")["Quantity"].sum().sort_values(ascending=False)
    else:
        quantity = pd.Series(dtype=float)

    if "Order ID" in df.columns:
        orders = df.groupby("Product")["Order ID"].nunique().sort_values(ascending=False)
    else:
        orders = pd.Series(dtype=int)

    total_products = int(len(revenue))
    best_product = None
    lowest_product = None
    best_revenue = 0.0
    lowest_revenue = 0.0

    if not revenue.empty:
        best_product = revenue.index[0]
        best_revenue = float(revenue.iloc[0])
        lowest_product = revenue.index[-1]
        lowest_revenue = float(revenue.iloc[-1])

    top_products = revenue.head(10).to_frame("Revenue")
    if not quantity.empty:
        top_products["Quantity Sold"] = quantity.reindex(top_products.index).fillna(0)
    if not orders.empty:
        top_products["Orders"] = orders.reindex(top_products.index).fillna(0).astype(int)
    top_products = top_products.reset_index().rename(columns={"index": "Product"})

    return {
        "product_revenue": revenue,
        "product_quantity": quantity,
        "product_orders": orders,
        "top_products": top_products,
        "best_product": best_product,
        "best_revenue": best_revenue,
        "lowest_product": lowest_product,
        "lowest_revenue": lowest_revenue,
        "total_products": total_products,
    }


def city_analysis(df: pd.DataFrame) -> dict:
    """
    Analyze sales performance by city.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned sales data.

    Returns
    -------
    dict
        Keys:
          'city_revenue'   : Series (city -> revenue), sorted desc
          'city_orders'    : Series (city -> order count), sorted desc
          'city_quantity'  : Series (city -> quantity), sorted desc
          'top_city'       : str or None
          'top_city_revenue': float
          'total_cities'   : int
    """
    empty_result = {
        "city_revenue": pd.Series(dtype=float),
        "city_orders": pd.Series(dtype=int),
        "city_quantity": pd.Series(dtype=float),
        "top_city": None,
        "top_city_revenue": 0.0,
        "total_cities": 0,
    }

    if df.empty or "City" not in df.columns or "Sales" not in df.columns:
        return empty_result

    df = df.copy()
    city_revenue = df.groupby("City")["Sales"].sum().sort_values(ascending=False)

    if "Order ID" in df.columns:
        city_orders = df.groupby("City")["Order ID"].nunique().sort_values(ascending=False)
    else:
        city_orders = df.groupby("City")["Sales"].count().sort_values(ascending=False).astype(int)

    if "Quantity" in df.columns:
        city_quantity = df.groupby("City")["Quantity"].sum().sort_values(ascending=False)
    else:
        city_quantity = pd.Series(dtype=float)

    total_cities = int(len(city_revenue))
    top_city = None
    top_city_revenue = 0.0
    if not city_revenue.empty:
        top_city = city_revenue.index[0]
        top_city_revenue = float(city_revenue.iloc[0])

    return {
        "city_revenue": city_revenue,
        "city_orders": city_orders,
        "city_quantity": city_quantity,
        "top_city": top_city,
        "top_city_revenue": top_city_revenue,
        "total_cities": total_cities,
    }


def order_analysis(df: pd.DataFrame) -> dict:
    """
    Compute order-level KPIs.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned sales data.

    Returns
    -------
    dict
        Keys:
          'total_orders'       : int
          'total_revenue'      : float
          'average_order_value': float
          'total_quantity'     : float
          'unique_customers'   : int
    """
    result = {
        "total_orders": 0,
        "total_revenue": 0.0,
        "average_order_value": 0.0,
        "total_quantity": 0.0,
        "unique_customers": 0,
    }

    if df.empty:
        return result

    total_revenue = float(df["Sales"].sum()) if "Sales" in df.columns else 0.0

    if "Order ID" in df.columns:
        total_orders = int(df["Order ID"].nunique())
    else:
        total_orders = int(len(df))

    average_order_value = total_revenue / total_orders if total_orders else 0.0
    total_quantity = float(df["Quantity"].sum()) if "Quantity" in df.columns else 0.0
    unique_customers = (
        int(df["Customer ID"].nunique()) if "Customer ID" in df.columns else 0
    )

    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "average_order_value": round(average_order_value, 2),
        "total_quantity": total_quantity,
        "unique_customers": unique_customers,
    }


def compute_all_kpis(df: pd.DataFrame) -> dict:
    """
    Compute all KPIs for the dashboard in one call.

    Returns a dict combining order, monthly, product, and city results.
    """
    return {
        "orders": order_analysis(df),
        "monthly": monthly_sales_analysis(df),
        "products": product_analysis(df),
        "cities": city_analysis(df),
    }


def sales_growth(df: pd.DataFrame) -> dict:
    """
    Calculate month-over-month revenue growth/decline.

    Returns a dict with 'growth_percent', 'previous_month_revenue',
    'current_month_revenue', and 'trend' ('growth' / 'decline' / 'stable').
    """
    result = {
        "growth_percent": 0.0,
        "previous_month_revenue": 0.0,
        "current_month_revenue": 0.0,
        "trend": "stable",
    }

    monthly = monthly_sales_analysis(df)
    revenue = monthly["monthly_revenue"]
    if revenue.empty or len(revenue) < 2:
        return result

    previous = float(revenue.iloc[-2])
    current = float(revenue.iloc[-1])
    result["previous_month_revenue"] = previous
    result["current_month_revenue"] = current
    if previous > 0:
        result["growth_percent"] = round(((current - previous) / previous) * 100, 2)
    elif current > 0:
        result["growth_percent"] = 100.0

    if result["growth_percent"] > 1:
        result["trend"] = "growth"
    elif result["growth_percent"] < -1:
        result["trend"] = "decline"
    else:
        result["trend"] = "stable"
    return result
