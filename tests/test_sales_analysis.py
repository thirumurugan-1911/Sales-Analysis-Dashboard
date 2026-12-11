"""
Unit tests for the sales_analysis module.
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd

from modules import sales_analysis


def _sample_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Order ID": [1, 2, 3, 4, 5],
            "Order Date": [
                "2024-01-05",
                "2024-02-10",
                "2024-02-15",
                "2024-03-01",
                "2024-03-10",
            ],
            "Product": ["Widget", "Gadget", "Widget", "Gadget", "Doohickey"],
            "Quantity": [2, 1, 3, 1, 5],
            "Price": [25.0, 50.0, 25.0, 50.0, 10.0],
            "Sales": [50.0, 50.0, 75.0, 50.0, 50.0],
            "City": ["NY", "LA", "NY", "LA", "Chicago"],
            "Customer ID": ["C1", "C2", "C1", "C3", "C4"],
        }
    )


def test_order_analysis():
    df = _sample_df()
    res = sales_analysis.order_analysis(df)
    assert res["total_orders"] == 5
    assert res["total_revenue"] == 275.0
    assert res["average_order_value"] == 55.0
    assert res["total_quantity"] == 12
    assert res["unique_customers"] == 4


def test_monthly_sales_analysis():
    df = _sample_df()
    res = sales_analysis.monthly_sales_analysis(df)
    assert res["total_months"] == 3
    assert res["highest_month"] == "2024-02"
    assert res["highest_revenue"] == 125.0
    assert res["lowest_month"] == "2024-01"
    assert res["lowest_revenue"] == 50.0


def test_product_analysis():
    df = _sample_df()
    res = sales_analysis.product_analysis(df)
    assert res["total_products"] == 3
    assert res["best_product"] == "Widget"
    assert res["best_revenue"] == 125.0
    assert res["lowest_product"] == "Doohickey"
    assert not res["top_products"].empty


def test_city_analysis():
    df = _sample_df()
    res = sales_analysis.city_analysis(df)
    assert res["total_cities"] == 3
    assert res["top_city"] == "NY"
    assert res["top_city_revenue"] == 125.0


def test_compute_all_kpis():
    df = _sample_df()
    kpis = sales_analysis.compute_all_kpis(df)
    assert set(kpis.keys()) == {"orders", "monthly", "products", "cities"}
    assert kpis["orders"]["total_revenue"] == 275.0


def test_empty_dataframe_safe():
    df = pd.DataFrame(
        columns=[
            "Order ID",
            "Order Date",
            "Product",
            "Quantity",
            "Sales",
            "City",
        ]
    )
    assert sales_analysis.order_analysis(df)["total_orders"] == 0
    assert sales_analysis.monthly_sales_analysis(df)["total_months"] == 0
    assert sales_analysis.product_analysis(df)["total_products"] == 0
    assert sales_analysis.city_analysis(df)["total_cities"] == 0


def test_sales_growth_needs_two_months():
    df = _sample_df()
    growth = sales_analysis.sales_growth(df)
    assert "growth_percent" in growth
    assert growth["trend"] in ("growth", "decline", "stable")
