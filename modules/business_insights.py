"""
Business Insights Module
========================

Generates automatic, data-driven business insights from the actual
analysis results. No hardcoded or fake statistics are used.

Each insight is a plain-language string suitable for display on the
Business Insights page of the application.
"""

from __future__ import annotations

from typing import Optional

import pandas as pd


def _fmt_currency(value: float) -> str:
    return f"${value:,.2f}"


def _fmt_number(value) -> str:
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return str(value)


def generate_insights(df: pd.DataFrame, analysis: dict) -> list:
    """Generate business insights from analysis results.

    Parameters
    ----------
    df : pandas.DataFrame
        Cleaned sales data.
    analysis : dict
        Output of sales_analysis.compute_all_kpis() optionally extended
        with 'growth' (sales_growth result).

    Returns
    -------
    list of dict
        Each dict: {'title': str, 'insight': str, 'type': str}
        type is one of: 'success', 'warning', 'info', 'neutral'
    """
    insights = []

    if df is None or df.empty:
        insights.append(
            {
                "title": "No data available",
                "insight": "Upload a sales dataset to generate business insights.",
                "type": "info",
            }
        )
        return insights

    orders = analysis.get("orders", {}) or {}
    monthly = analysis.get("monthly", {}) or {}
    products = analysis.get("products", {}) or {}
    cities = analysis.get("cities", {}) or {}
    growth = analysis.get("growth") or {}

    total_revenue = orders.get("total_revenue", 0.0)
    total_orders = orders.get("total_orders", 0)
    aov = orders.get("average_order_value", 0.0)
    total_quantity = orders.get("total_quantity", 0)
    unique_customers = orders.get("unique_customers", 0)

    # Revenue overview
    customer_line = ""
    if unique_customers:
        customer_line = (
            f"With {_fmt_number(unique_customers)} unique customer(s), "
            f"each customer contributed an average of "
            f"{_fmt_currency(total_revenue / max(unique_customers, 1))}."
        )
    insights.append(
        {
            "title": "Total Revenue",
            "insight": (
                f"The dataset recorded {_fmt_currency(total_revenue)} in total revenue "
                f"across {_fmt_number(total_orders)} orders. {customer_line}"
            ),
            "type": "info",
        }
    )

    insights.append(
        {
            "title": "Average Order Value",
            "insight": (
                f"The average order value is {_fmt_currency(aov)}. "
                f"A total of {_fmt_number(total_quantity)} unit(s) were sold."
            ),
            "type": "neutral",
        }
    )

    # Best / worst month
    highest_month = monthly.get("highest_month")
    lowest_month = monthly.get("lowest_month")
    highest_revenue = monthly.get("highest_revenue", 0.0)
    lowest_revenue = monthly.get("lowest_revenue", 0.0)

    if highest_month:
        insights.append(
            {
                "title": "Highest-Revenue Month",
                "insight": (
                    f"{highest_month} was the best-performing month with "
                    f"{_fmt_currency(highest_revenue)} in sales."
                ),
                "type": "success",
            }
        )

    if lowest_month and lowest_month != highest_month:
        insights.append(
            {
                "title": "Lowest-Revenue Month",
                "insight": (
                    f"{lowest_month} recorded the lowest revenue at "
                    f"{_fmt_currency(lowest_revenue)}."
                ),
                "type": "warning",
            }
        )

    # Best / lowest product
    best_product = products.get("best_product")
    best_product_revenue = products.get("best_revenue", 0.0)
    lowest_product = products.get("lowest_product")
    lowest_product_revenue = products.get("lowest_revenue", 0.0)

    if best_product:
        share = (best_product_revenue / total_revenue * 100) if total_revenue else 0
        insights.append(
            {
                "title": "Best-Selling Product",
                "insight": (
                    f"{best_product} is the top-performing product, generating "
                    f"{_fmt_currency(best_product_revenue)} "
                    f"({share:.1f}% of total revenue)."
                ),
                "type": "success",
            }
        )

    if lowest_product and lowest_product != best_product:
        insights.append(
            {
                "title": "Lowest-Performing Product",
                "insight": (
                    f"{lowest_product} recorded the lowest revenue at "
                    f"{_fmt_currency(lowest_product_revenue)}. "
                    f"Consider reviewing its pricing, promotion, or stock levels."
                ),
                "type": "warning",
            }
        )

    # Best city
    top_city = cities.get("top_city")
    top_city_revenue = cities.get("top_city_revenue", 0.0)
    total_cities = cities.get("total_cities", 0)

    if top_city:
        share = (top_city_revenue / total_revenue * 100) if total_revenue else 0
        insights.append(
            {
                "title": "Highest-Performing City",
                "insight": (
                    f"{top_city} leads all cities with "
                    f"{_fmt_currency(top_city_revenue)} "
                    f"({share:.1f}% of total revenue) across "
                    f"{total_cities} city/cities tracked."
                ),
                "type": "success",
            }
        )

    # Sales growth / decline
    trend = growth.get("trend", "stable")
    growth_percent = growth.get("growth_percent", 0.0)
    current = growth.get("current_month_revenue", 0.0)
    previous = growth.get("previous_month_revenue", 0.0)
    monthly_revenue = monthly.get("monthly_revenue")

    if trend == "growth" and monthly_revenue is not None and len(monthly_revenue) > 1:
        insights.append(
            {
                "title": "Sales Growth",
                "insight": (
                    f"Sales grew by {growth_percent:.1f}% compared to the previous month "
                    f"({_fmt_currency(previous)} -> {_fmt_currency(current)})."
                ),
                "type": "success",
            }
        )
    elif trend == "decline" and monthly_revenue is not None and len(monthly_revenue) > 1:
        insights.append(
            {
                "title": "Sales Decline",
                "insight": (
                    f"Sales declined by {abs(growth_percent):.1f}% compared to the previous month "
                    f"({_fmt_currency(previous)} -> {_fmt_currency(current)}). "
                    f"Investigate causes such as seasonality, stockouts, or reduced demand."
                ),
                "type": "warning",
            }
        )
    else:
        insights.append(
            {
                "title": "Sales Trend",
                "insight": (
                    "Revenue remained relatively stable between the last two months."
                    if monthly_revenue is not None and len(monthly_revenue) > 1
                    else "Not enough months of data to calculate a sales trend."
                ),
                "type": "neutral",
            }
        )

    # Low-performing products (bottom 25% by revenue)
    product_revenue = products.get("product_revenue")
    if product_revenue is not None and not product_revenue.empty:
        low_threshold = product_revenue.quantile(0.25)
        low_performers = product_revenue[product_revenue <= low_threshold]
        low_list = ", ".join(str(p) for p in low_performers.index[:5])
        if low_list:
            insights.append(
                {
                    "title": "Low-Sales Products",
                    "insight": (
                        f"The following products fall in the lowest sales quartile "
                        f"(<= {_fmt_currency(float(low_threshold))}): {low_list}. "
                        f"Consider bundling, discounting, or discontinuing them."
                    ),
                    "type": "warning",
                }
            )

    return insights


def insight_badges(df: pd.DataFrame) -> list:
    """Return short one-line highlight strings for the dashboard."""
    badges = []
    if df is None or df.empty:
        return badges

    total_revenue = (
        float(df["Sales"].sum()) if "Sales" in df.columns else 0.0
    )
    badges.append(f"Total Revenue: {_fmt_currency(total_revenue)}")

    if "City" in df.columns and total_revenue:
        top_city = df.groupby("City")["Sales"].sum().idxmax()
        badges.append(f"Top City: {top_city}")

    if "Product" in df.columns and total_revenue:
        top_product = df.groupby("Product")["Sales"].sum().idxmax()
        badges.append(f"Top Product: {top_product}")

    return badges
