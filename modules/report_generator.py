"""
Report Generator Module
=======================

Generates downloadable artefacts:

* Cleaned dataset as CSV (in-memory bytes)
* Monthly sales report CSV
* Product performance report CSV
* City performance report CSV
* PDF analysis report (optional, requires reportlab)

All functions return bytes or file paths and never modify the source data.
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

import pandas as pd


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convert a DataFrame to UTF-8 CSV bytes (no index)."""
    return df.to_csv(index=False).encode("utf-8")


def monthly_report_bytes(
    monthly_revenue: pd.Series, monthly_orders: pd.Series
) -> bytes:
    """Build monthly sales report CSV bytes."""
    records = []
    for month in monthly_revenue.index:
        records.append(
            {
                "Month": str(month),
                "Revenue": float(monthly_revenue.loc[month]),
                "Orders": int(monthly_orders.loc[month])
                if month in monthly_orders.index
                else 0,
            }
        )
    report_df = pd.DataFrame(records)
    total_row = pd.DataFrame(
        [
            {
                "Month": "TOTAL",
                "Revenue": float(monthly_revenue.sum()),
                "Orders": int(monthly_orders.sum()),
            }
        ]
    )
    report_df = pd.concat([report_df, total_row], ignore_index=True)
    return dataframe_to_csv_bytes(report_df)


def product_report_bytes(top_products: pd.DataFrame) -> bytes:
    """Build product performance report CSV bytes."""
    df = top_products.copy()
    if "Revenue" in df.columns:
        df = df.sort_values("Revenue", ascending=False)
    return dataframe_to_csv_bytes(df)


def city_report_bytes(
    city_revenue: pd.Series, city_orders: pd.Series
) -> bytes:
    """Build city performance report CSV bytes."""
    records = []
    for city in city_revenue.index:
        records.append(
            {
                "City": city,
                "Revenue": float(city_revenue.loc[city]),
                "Orders": int(city_orders.loc[city])
                if city in city_orders.index
                else 0,
            }
        )
    report_df = pd.DataFrame(records)
    total_row = pd.DataFrame(
        [
            {
                "City": "TOTAL",
                "Revenue": float(city_revenue.sum()),
                "Orders": int(city_orders.sum()),
            }
        ]
    )
    report_df = pd.concat([report_df, total_row], ignore_index=True)
    return dataframe_to_csv_bytes(report_df)


def generate_pdf_report(
    df: pd.DataFrame,
    analysis: dict,
    insights: list,
    output_dir: str = "reports",
    filename: Optional[str] = None,
) -> Optional[str]:
    """Generate a PDF analysis report using reportlab.

    Returns the file path on success, or None if reportlab is unavailable
    or generation fails.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError:
        return None

    if filename is None:
        filename = (
            "sales_analysis_report_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".pdf"
        )

    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)

    orders = analysis.get("orders", {}) or {}
    monthly = analysis.get("monthly", {}) or {}
    products = analysis.get("products", {}) or {}
    cities = analysis.get("cities", {}) or {}

    doc = SimpleDocTemplate(filepath, pagesize=letter)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        textColor=colors.HexColor("#16324f"),
    )
    h2 = ParagraphStyle(
        "H2", parent=styles["Heading2"], textColor=colors.HexColor("#16324f")
    )
    normal = styles["Normal"]

    story = []
    story.append(Paragraph("Sales Data Analysis Report", title_style))
    story.append(
        Paragraph(
            "Generated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"), normal
        )
    )
    story.append(Spacer(1, 12))

    # KPI summary table
    story.append(Paragraph("Key Performance Indicators", h2))
    kpi_data = [
        ["Metric", "Value"],
        ["Total Revenue", "${:,.2f}".format(orders.get("total_revenue", 0))],
        ["Total Orders", "{:,}".format(orders.get("total_orders", 0))],
        [
            "Average Order Value",
            "${:,.2f}".format(orders.get("average_order_value", 0)),
        ],
        ["Total Quantity Sold", "{:,}".format(orders.get("total_quantity", 0))],
        [
            "Unique Customers",
            "{:,}".format(orders.get("unique_customers", 0)),
        ],
        ["Total Products", "{:,}".format(products.get("total_products", 0))],
        ["Total Cities", "{:,}".format(cities.get("total_cities", 0))],
    ]
    table = Table(kpi_data, colWidths=[220, 120])
    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#16324f"),
                ),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, colors.HexColor("#eef3f8")],
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#c9d4df"),
                ),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 16))

    # Top products
    story.append(Paragraph("Top Products", h2))
    top_products = products.get("top_products")
    if top_products is not None and not top_products.empty:
        prod_rows = [["Product", "Revenue", "Orders", "Quantity Sold"]]
        for _, row in top_products.head(10).iterrows():
            prod_rows.append(
                [
                    str(row.get("Product", "")),
                    "${:,.2f}".format(float(row.get("Revenue", 0))),
                    "{:,}".format(int(row.get("Orders", 0))),
                    "{:,}".format(float(row.get("Quantity Sold", 0))),
                ]
            )
        pt = Table(prod_rows, colWidths=[160, 100, 80, 100])
        pt.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#16324f"),
                    ),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#eef3f8")],
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#c9d4df"),
                    ),
                    ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(pt)
    else:
        story.append(Paragraph("No product data available.", normal))
    story.append(Spacer(1, 16))

    # City performance
    story.append(Paragraph("City Performance", h2))
    city_revenue = cities.get("city_revenue")
    city_orders = cities.get("city_orders")
    if city_revenue is not None and not city_revenue.empty:
        city_rows = [["City", "Revenue", "Orders"]]
        for city in city_revenue.index:
            city_rows.append(
                [
                    str(city),
                    "${:,.2f}".format(float(city_revenue.loc[city])),
                    "{:,}".format(
                        int(city_orders.loc[city])
                        if city in city_orders.index
                        else 0
                    ),
                ]
            )
        ct = Table(city_rows, colWidths=[160, 120, 100])
        ct.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        colors.HexColor("#16324f"),
                    ),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#eef3f8")],
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        colors.HexColor("#c9d4df"),
                    ),
                    ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(ct)
    else:
        story.append(Paragraph("No city data available.", normal))
    story.append(Spacer(1, 16))

    # Business insights
    story.append(Paragraph("Business Insights", h2))
    for item in insights or []:
        story.append(
            Paragraph(
                "• "
                + str(item.get("title", ""))
                + ": "
                + str(item.get("insight", "")),
                normal,
            )
        )
        story.append(Spacer(1, 6))

    doc.build(story)
    return filepath
