"""
Visualization Module
====================

Creates interactive Plotly charts for the Sales Data Analysis app:

* Monthly revenue line chart
* Top-selling products bar chart
* City-wise revenue bar chart
* Product category pie chart (only when category data exists)
* Sales distribution histogram
* Quantity vs revenue scatter comparison

All charts use a consistent navy-blue theme, readable labels, legends,
tooltips, and responsive sizing. Each function returns a plotly Figure
object.
"""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Professional dark navy-blue palette.
NAVY = "#4ea3e3"
BLUE = "#4ea3e3"
LIGHT_BLUE = "#7fc4f5"
ACCENT_TEAL = "#1a936f"

NAVY_PALETTE = [
    BLUE, LIGHT_BLUE, ACCENT_TEAL, "#2b6cb0", "#1d4e89", "#16324f", "#7fd4b5",
]

# Dark theme styling constants.
_DARK_BG = "#1a2735"
_DARK_PLOT = "#16222f"
_TEXT = "#e8eef5"
_GRID = "#2c3e4f"
_LINE = "#3a4f63"
_TITLE = "#ffffff"


def _style_fig(fig: go.Figure, height: int = 460) -> go.Figure:
    """Apply consistent dark styling to a Plotly figure."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=_DARK_BG,
        plot_bgcolor=_DARK_PLOT,
        font=dict(
            family="Segoe UI, Roboto, Helvetica, Arial, sans-serif",
            size=12,
            color=_TEXT,
        ),
        title=dict(
            font=dict(
                size=16,
                color=_TITLE,
                family="Segoe UI, Roboto, Helvetica, Arial, sans-serif",
            )
        ),
        legend=dict(
            font=dict(size=11, color=_TEXT),
            bgcolor="rgba(26,39,53,0.8)",
            bordercolor=_GRID,
            borderwidth=1,
        ),
        margin=dict(l=60, r=30, t=70, b=60),
        height=height,
        autosize=True,
    )
    fig.update_xaxes(
        title_font=dict(size=12, color=_TEXT),
        tickfont=dict(size=11, color=_TEXT),
        gridcolor=_GRID,
        linecolor=_LINE,
        zerolinecolor=_LINE,
    )
    fig.update_yaxes(
        title_font=dict(size=12, color=_TEXT),
        tickfont=dict(size=11, color=_TEXT),
        gridcolor=_GRID,
        linecolor=_LINE,
        zerolinecolor=_LINE,
    )
    return fig


def monthly_revenue_chart(monthly_revenue: pd.Series) -> go.Figure:
    """Monthly revenue line chart with markers."""
    fig = go.Figure()

    if monthly_revenue is None or monthly_revenue.empty:
        fig = _style_fig(fig)
        fig.update_layout(title="Monthly Revenue Trend - No data available")
        return fig

    months = [str(m) for m in monthly_revenue.index]
    values = monthly_revenue.values.astype(float)

    fig.add_trace(
        go.Scatter(
            x=months,
            y=values,
            mode="lines+markers",
            name="Revenue",
            line=dict(color=BLUE, width=3),
            marker=dict(
                size=8,
                color=NAVY,
                line=dict(width=2, color="white"),
            ),
            hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>",
        )
    )

    fig.update_layout(
        title="Monthly Revenue Trend",
        xaxis_title="Month",
        yaxis_title="Revenue (USD)",
    )
    fig.update_yaxes(tickprefix="$", separatethousands=True)
    return _style_fig(fig)


def top_products_chart(top_products: pd.DataFrame) -> go.Figure:
    """Bar chart of top-selling products by revenue."""
    fig = go.Figure()

    if top_products is None or top_products.empty:
        fig = _style_fig(fig)
        fig.update_layout(title="Top-Selling Products - No data available")
        return fig

    df = top_products.copy()
    df = df.sort_values("Revenue", ascending=True)

    fig.add_trace(
        go.Bar(
            x=df["Revenue"],
            y=df["Product"],
            orientation="h",
            marker=dict(
                color=BLUE,
                line=dict(color=NAVY, width=1),
            ),
            hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.2f}<extra></extra>",
        )
    )

    fig.update_layout(
        title="Top 10 Selling Products by Revenue",
        xaxis_title="Revenue (USD)",
        yaxis_title="Product",
        yaxis=dict(autorange="reversed"),
    )
    fig.update_xaxes(tickprefix="$", separatethousands=True)
    return _style_fig(fig)


def city_revenue_chart(city_revenue: pd.Series) -> go.Figure:
    """Bar chart of revenue by city."""
    fig = go.Figure()

    if city_revenue is None or city_revenue.empty:
        fig = _style_fig(fig)
        fig.update_layout(title="City-wise Revenue - No data available")
        return fig

    df = city_revenue.sort_values(ascending=True).to_frame("Revenue").reset_index()
    df.columns = ["City", "Revenue"]

    fig.add_trace(
        go.Bar(
            x=df["Revenue"],
            y=df["City"],
            orientation="h",
            marker=dict(
                color=LIGHT_BLUE,
                line=dict(color=NAVY, width=1),
            ),
            hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.2f}<extra></extra>",
        )
    )

    fig.update_layout(
        title="Revenue by City",
        xaxis_title="Revenue (USD)",
        yaxis_title="City",
        yaxis=dict(autorange="reversed"),
    )
    fig.update_xaxes(tickprefix="$", separatethousands=True)
    return _style_fig(fig)


def category_pie_chart(df: pd.DataFrame) -> go.Figure:
    """Pie chart of revenue by product category."""
    fig = go.Figure()

    if df is None or df.empty or "Category" not in df.columns:
        fig = _style_fig(fig)
        fig.update_layout(
            title="Product Category Distribution - No category data available"
        )
        fig.update_layout(showlegend=False)
        return fig

    if "Sales" not in df.columns:
        fig = _style_fig(fig)
        fig.update_layout(
            title="Product Category Distribution - Sales data unavailable"
        )
        return fig

    category_sales = df.groupby("Category")["Sales"].sum()
    if category_sales.empty:
        fig = _style_fig(fig)
        fig.update_layout(title="Product Category Distribution - No data available")
        return fig

    fig.add_trace(
        go.Pie(
            labels=category_sales.index.astype(str),
            values=category_sales.values.astype(float),
            hole=0.42,
            marker=dict(
                colors=NAVY_PALETTE,
                line=dict(color="white", width=2),
            ),
            textposition="inside",
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.2f} (%{percent})<extra></extra>",
        )
    )

    fig.update_layout(
        title="Revenue by Product Category",
        legend=dict(
            orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5
        ),
        margin=dict(l=20, r=20, t=70, b=80),
    )
    return _style_fig(fig, height=440)


def sales_distribution_chart(df: pd.DataFrame) -> go.Figure:
    """Histogram of order sales values."""
    fig = go.Figure()

    if df is None or df.empty or "Sales" not in df.columns:
        fig = _style_fig(fig)
        fig.update_layout(title="Sales Distribution - No data available")
        return fig

    sales = df["Sales"].dropna()
    if sales.empty:
        fig = _style_fig(fig)
        fig.update_layout(title="Sales Distribution - No data available")
        return fig

    fig.add_trace(
        go.Histogram(
            x=sales,
            nbinsx=20,
            marker=dict(
                color=BLUE,
                line=dict(color=NAVY, width=1),
            ),
            opacity=0.85,
            hovertemplate="Revenue range: %{x}<br>Orders: %{y}<extra></extra>",
        )
    )

    fig.update_layout(
        title="Sales Distribution (Order Values)",
        xaxis_title="Sales per Order (USD)",
        yaxis_title="Number of Orders",
        bargap=0.12,
    )
    fig.update_xaxes(tickprefix="$", separatethousands=True)
    return _style_fig(fig)


def quantity_vs_revenue_chart(df: pd.DataFrame) -> go.Figure:
    """Scatter plot comparing quantity vs revenue per order."""
    fig = go.Figure()

    if (
        df is None
        or df.empty
        or "Quantity" not in df.columns
        or "Sales" not in df.columns
    ):
        fig = _style_fig(fig)
        fig.update_layout(title="Quantity vs Revenue - No data available")
        return fig

    plot_df = df.dropna(subset=["Quantity", "Sales"])
    if plot_df.empty:
        fig = _style_fig(fig)
        fig.update_layout(title="Quantity vs Revenue - No data available")
        return fig

    color_col = "City" if "City" in plot_df.columns else None

    hover_cols = ["Product", "City", "Order Date"]
    hover_data = hover_cols if all(c in plot_df.columns for c in hover_cols) else None

    fig = px.scatter(
        plot_df,
        x="Quantity",
        y="Sales",
        color=color_col,
        size="Sales",
        hover_data=hover_data,
        color_discrete_sequence=NAVY_PALETTE,
    )
    fig.update_traces(
        marker=dict(line=dict(width=1, color="white")),
        hovertemplate="<b>%{customdata[0] if customdata else ''}</b><br>"
        "Quantity: %{x}<br>Revenue: $%{y:,.2f}<extra></extra>",
    )
    fig.update_layout(
        title="Quantity vs Revenue by Order",
        xaxis_title="Quantity Sold",
        yaxis_title="Revenue (USD)",
    )
    fig.update_yaxes(tickprefix="$", separatethousands=True)
    return _style_fig(fig)
