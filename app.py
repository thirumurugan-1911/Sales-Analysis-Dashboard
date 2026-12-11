"""
Sales Data Analysis Application
================================

Professional Streamlit frontend for analyzing sales datasets.

Modules (backend): modules/data_loader.py, data_cleaner.py,
sales_analysis.py, visualizations.py, business_insights.py,
report_generator.py

Run:
    streamlit run app.py
"""

from __future__ import annotations

import io
import os
import sys

import pandas as pd
import streamlit as st

# Make local modules importable when run from any working directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules import (
    data_loader,
    data_cleaner,
    sales_analysis,
    visualizations,
    business_insights,
    report_generator,
)

PAGE_ICONS = {
    "Dashboard Overview": "📊",
    "Upload Sales Dataset": "📁",
    "Data Cleaning": "🧹",
    "Sales Analysis": "🔎",
    "Data Visualization": "📈",
    "Business Insights": "💡",
    "Export & Reports": "💾",
    "Settings": "⚙️",
}

PAGES = list(PAGE_ICONS.keys())

CSS_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "assets", "style.css"
)

REQUIRED_COLUMNS_DISPLAY = [
    "Order Date", "Product", "Quantity", "Sales", "City"
]


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

def init_session_state() -> None:
    """Initialize default session state values."""
    defaults = {
        "raw_df": None,
        "cleaned_df": None,
        "cleaning_report": None,
        "file_infos": [],
        "analysis": None,
        "insights": [],
        "messages_success": [],
        "messages_error": [],
        "confirm_action": None,  # tuple: (action_name, payload)
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def push_success(msg: str) -> None:
    st.session_state.messages_success.append(msg)


def push_error(msg: str) -> None:
    st.session_state.messages_error.append(msg)


def show_messages() -> None:
    """Display queued success/error messages and clear the queue."""
    for msg in st.session_state.messages_success:
        st.success(msg)
    st.session_state.messages_success = []
    for msg in st.session_state.messages_error:
        st.error(msg)
    st.session_state.messages_error = []


def get_active_df() -> pd.DataFrame | None:
    """Return cleaned data if available, otherwise raw data."""
    if st.session_state.cleaned_df is not None:
        return st.session_state.cleaned_df
    return st.session_state.raw_df


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------

def load_css() -> str:
    with open(CSS_PATH, "r", encoding="utf-8") as f:
        return f.read()


def kpi_card(title: str, value: str, delta: str | None = None, kind: str = "primary") -> str:
    """Build HTML for a KPI card."""
    delta_html = f'<span class="kpi-delta">{delta}</span>' if delta else ""
    return (
        '<div class="kpi-card ' + kind + '">'
        '<span class="kpi-label">' + title + "</span>"
        '<p class="kpi-value">' + value + "</p>"
        + delta_html +
        "</div>"
    )


def insight_card(item: dict) -> str:
    """Build HTML for a business-insight card."""
    itype = item.get("type", "info")
    return (
        '<div class="insight-card">'
        '<div class="insight-badge ' + itype + '">'
        + ("✓" if itype == "success" else "!" if itype == "warning" else "i")
        + "</div>"
        '<div class="insight-body">'
        '<p class="insight-title">' + str(item.get("title", "")) + "</p>"
        '<p class="insight-text">' + str(item.get("insight", "")) + "</p>"
        "</div></div>"
    )


def render_header() -> None:
    st.markdown(
        """
        <div class="app-header">
            <h1>📊 Sales Data Analysis</h1>
            <p>Professional sales analytics dashboard — upload, clean, analyze,
               and export your sales data. All figures are computed from your
               uploaded dataset; nothing is hardcoded.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> str:
    """Render sidebar navigation and return the selected page."""
    st.sidebar.markdown('<div class="sidebar-brand">Sales Analytics</div>', unsafe_allow_html=True)
    st.sidebar.markdown(
        '<div class="sidebar-tagline">Week 2 Internship Project<br>'
        'Professional Sales Data Analysis Platform</div>',
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("### Navigation")

    labels = [PAGE_ICONS[p] + " " + p for p in PAGES]
    selected_label = st.sidebar.radio("Go to", labels, label_visibility="collapsed")
    page = selected_label.split(" ", 1)[1]

    st.sidebar.markdown("---")

    # Quick status
    df = get_active_df()
    if df is not None:
        st.sidebar.markdown("### Dataset Status")
        st.sidebar.metric("Rows", f"{len(df):,}")
        st.sidebar.metric("Columns", f"{df.shape[1]}")
        if st.session_state.cleaning_report:
            rep = st.session_state.cleaning_report
            st.sidebar.caption(
                "Cleaned: "
                + str(rep["summary"]["after_rows"])
                + " rows ("
                + str(rep["summary"]["rows_removed"])
                + " removed)"
            )
    else:
        st.sidebar.info("No dataset loaded yet.")

    st.sidebar.markdown("---")
    st.sidebar.caption("Built with Python, Pandas, Plotly & Streamlit")
    return page


# ---------------------------------------------------------------------------
# Page: Upload
# ---------------------------------------------------------------------------

def render_upload_page() -> None:
    st.subheader("Upload Sales Dataset")
    st.markdown(
        "Upload one or more sales CSV files. Files are combined automatically. "
        "Required columns: <b>" + "</b>, <b>".join(REQUIRED_COLUMNS_DISPLAY) + "</b>."
        " Common column variations (e.g. Date, Revenue, Qty) are detected.",
        unsafe_allow_html=True,
    )

    col_upl, col_sample = st.columns([3, 1])
    with col_upl:
        uploaded = st.file_uploader(
            "Choose CSV file(s)",
            type=["csv"],
            accept_multiple_files=True,
            key="csv_uploader",
        )
    with col_sample:
        st.write("")
        st.write("")
        load_sample = st.button(
            "📥 Load Sample Data",
            use_container_width=True,
            key="btn_load_sample",
            help="Load the bundled synthetic sample dataset for testing.",
        )

    if load_sample:
        try:
            csv_bytes = data_loader.sample_csv_bytes()
            df = data_loader.load_csv(
                io.BytesIO(csv_bytes), source_name="sample_sales.csv"
            )
            st.session_state.raw_df = df
            st.session_state.cleaned_df = df.copy()
            st.session_state.cleaning_report = None
            st.session_state.analysis = None
            st.session_state.insights = []
            info = data_loader.get_file_info("sample_sales.csv")
            info["size"] = len(csv_bytes)
            info = data_loader.update_file_info(info, df)
            st.session_state.file_infos = [info]
            push_success(
                "Sample dataset loaded (" + str(len(df)) + " rows, "
                + str(df.shape[1]) + " columns)."
            )
            st.rerun()
        except Exception as exc:
            push_error("Failed to load sample data: " + str(exc))

    if uploaded:
        st.markdown("### Selected Files")
        file_rows = []
        for f in uploaded:
            info = data_loader.get_file_info(f)
            file_rows.append(info)
        info_df = pd.DataFrame(file_rows)
        st.dataframe(
            info_df[["name", "size_kb"]].rename(
                columns={"name": "File Name", "size_kb": "Size (KB)"}
            ),
            use_container_width=True,
            hide_index=True,
        )

        col_load, col_hint = st.columns([2, 3])
        with col_load:
            load_btn = st.button(
                "🚀 Load & Combine Files",
                type="primary",
                use_container_width=True,
                key="btn_load_files",
            )
        with col_hint:
            st.caption(
                "Tip: column names like Date, Revenue, Qty, Customer ID are "
                "automatically mapped to the standard schema."
            )

        if load_btn:
            try:
                combined, errors = data_loader.load_multiple_csvs(uploaded)
                if combined is None:
                    push_error("No valid CSV files could be loaded.")
                    for err in errors:
                        push_error(err["file"] + ": " + err["error"])
                else:
                    st.session_state.raw_df = combined
                    st.session_state.cleaned_df = combined.copy()
                    st.session_state.cleaning_report = None
                    st.session_state.analysis = None
                    st.session_state.insights = []
                    st.session_state.file_infos = [
                        data_loader.get_file_info(f) for f in uploaded
                    ]
                    if errors:
                        for err in errors:
                            push_error("Skipped " + err["file"] + ": " + err["error"])
                    push_success(
                        "Loaded " + str(len(uploaded)) + " file(s). Combined dataset: "
                        + str(len(combined)) + " rows × " + str(combined.shape[1]) + " columns."
                    )
                    st.rerun()
            except ValueError as exc:
                push_error(str(exc))
            except Exception as exc:  # defensive
                push_error("Unexpected error while loading files: " + str(exc))

    # Preview of currently loaded data
    df = get_active_df()
    if df is not None:
        st.markdown("---")
        st.markdown("### Currently Loaded Data Preview")
        st.caption(
            "Showing the first 10 rows of the "
            + ("cleaned" if st.session_state.cleaned_df is not None else "raw")
            + " dataset."
        )
        st.dataframe(df.head(10), use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Page: Data Cleaning
# ---------------------------------------------------------------------------

def render_cleaning_page() -> None:
    st.subheader("Data Cleaning")
    df = st.session_state.raw_df
    if df is None:
        st.info("Upload a dataset first on the Upload Sales Dataset page.")
        return

    st.markdown("### Before Cleaning")
    missing_before = data_cleaner.detect_missing_values(df)
    dups_before = data_cleaner.count_duplicates(df)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("Total Rows", f"{len(df):,}", kind="info"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("Columns", f"{df.shape[1]}", kind="info"), unsafe_allow_html=True)
    with c3:
        st.markdown(
            kpi_card("Missing Cells", f"{missing_before['__total__']:,}", kind="warning"),
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(kpi_card("Duplicate Rows", f"{dups_before:,}", kind="warning"), unsafe_allow_html=True)

    with st.expander("Missing values by column", expanded=False):
        miss_df = pd.DataFrame(
            [
                {"Column": c, "Missing Values": n}
                for c, n in missing_before.items()
                if c != "__total__" and n > 0
            ]
        )
        if miss_df.empty:
            st.caption("No missing values detected.")
        else:
            st.dataframe(miss_df, use_container_width=True, hide_index=True)

    st.markdown("### Cleaning Options")
    col_o1, col_o2 = st.columns(2)
    with col_o1:
        remove_dups = st.checkbox("Remove duplicate records", value=True)
        convert_dates = st.checkbox("Convert 'Order Date' to datetime", value=True)
        convert_numbers = st.checkbox("Convert numeric columns (Quantity, Price, Sales)", value=True)
    with col_o2:
        trim_text = st.checkbox("Trim whitespace from text", value=True)
        missing_strategy_label = st.selectbox(
            "Missing value strategy",
            [
                "Drop rows with missing values",
                "Drop columns with missing values",
                "Fill numeric missing values with constant",
                "Fill numeric missing values with column mean",
            ],
            index=0,
        )
        fill_value = 0.0
        if missing_strategy_label.startswith("Fill numeric missing values with constant"):
            fill_value = st.number_input("Fill value", value=0.0, step=1.0)

    strategy_map = {
        "Drop rows with missing values": "drop_rows",
        "Drop columns with missing values": "drop_columns",
        "Fill numeric missing values with constant": "fill_numeric",
        "Fill numeric missing values with column mean": "fill_mean",
    }

    if st.button("🧹 Clean Dataset", type="primary", use_container_width=True, key="btn_clean"):
        try:
            with st.spinner("Cleaning dataset..."):
                cleaned, report = data_cleaner.clean_dataset(
                    df,
                    remove_dups=remove_dups,
                    missing_strategy=strategy_map[missing_strategy_label],
                    fill_value=fill_value,
                    convert_dates=convert_dates,
                    convert_numbers=convert_numbers,
                    trim_text=trim_text,
                )
            st.session_state.cleaned_df = cleaned
            st.session_state.cleaning_report = report
            st.session_state.analysis = None
            st.session_state.insights = []
            push_success(
                "Cleaning complete: " + str(report["summary"]["after_rows"])
                + " row(s) remain from " + str(report["summary"]["before_rows"])
                + " (" + str(report["summary"]["rows_removed"]) + " removed)."
            )
            st.rerun()
        except Exception as exc:
            push_error("Cleaning failed: " + str(exc))

    # After-cleaning report
    if st.session_state.cleaning_report:
        st.markdown("---")
        st.markdown("### Cleaning Report (Before → After)")
        rep = st.session_state.cleaning_report
        summ = rep["summary"]
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(
                kpi_card("Rows Before", f"{summ['before_rows']:,}", kind="info"), unsafe_allow_html=True
            )
        with c2:
            st.markdown(
                kpi_card("Rows After", f"{summ['after_rows']:,}", kind="success"), unsafe_allow_html=True
            )
        with c3:
            st.markdown(
                kpi_card("Missing Before", f"{summ['before_missing']:,}", kind="warning"), unsafe_allow_html=True
            )
        with c4:
            st.markdown(
                kpi_card("Missing After", f"{summ['after_missing']:,}", kind="success"), unsafe_allow_html=True
            )

        with st.expander("Cleaning steps performed", expanded=True):
            for step in rep.get("steps", []):
                st.write("• " + step)

        if rep.get("date_info", {}).get("invalid_count"):
            st.warning(
                "Date conversion: " + str(rep["date_info"]["invalid_count"])
                + " unparseable value(s) set to blank."
            )
        if rep.get("numeric_info", {}).get("negative_counts"):
            negs = {k: v for k, v in rep["numeric_info"]["negative_counts"].items() if v}
            if negs:
                st.warning(
                    "Negative values detected: " + ", ".join(
                        f"{k} ({v})" for k, v in negs.items()
                    )
                    + ". These were flagged but not silently removed."
                )

        st.markdown("### Cleaned Data Preview")
        st.dataframe(st.session_state.cleaned_df.head(10), use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Page: Sales Analysis
# ---------------------------------------------------------------------------

def render_analysis_page() -> None:
    st.subheader("Sales Analysis")
    df = get_active_df()
    if df is None:
        st.info("Upload a dataset first on the Upload Sales Dataset page.")
        return

    if st.session_state.analysis is None:
        st.session_state.analysis = sales_analysis.compute_all_kpis(df)
        st.session_state.analysis["growth"] = sales_analysis.sales_growth(df)
        st.session_state.insights = business_insights.generate_insights(
            df, st.session_state.analysis
        )

    analysis = st.session_state.analysis
    orders = analysis["orders"]
    monthly = analysis["monthly"]
    products = analysis["products"]
    cities = analysis["cities"]

    st.markdown("### Key Performance Indicators")
    kpi_cols = st.columns(6)
    cards = [
        ("Total Revenue", f"${orders['total_revenue']:,.2f}", None, "primary"),
        ("Total Orders", f"{orders['total_orders']:,}", None, "primary"),
        ("Average Order Value", f"${orders['average_order_value']:,.2f}", None, "info"),
        ("Total Products", f"{products['total_products']:,}", None, "info"),
        ("Total Customers", f"{orders['unique_customers']:,}", None, "info"),
        ("Best Performing City", cities["top_city"] or "—", None, "success"),
    ]
    for col, (title, value, delta, kind) in zip(kpi_cols, cards):
        with col:
            st.markdown(kpi_card(title, value, delta, kind), unsafe_allow_html=True)

    st.markdown("---")

    # Monthly summary
    st.markdown("### Monthly Sales Summary")
    monthly_revenue = monthly["monthly_revenue"]
    if not monthly_revenue.empty:
        month_rows = []
        for month in monthly_revenue.index:
            month_rows.append(
                {
                    "Month": str(month),
                    "Revenue": f"${float(monthly_revenue.loc[month]):,.2f}",
                    "Orders": (
                        f"{int(monthly['monthly_orders'].loc[month]):,}"
                        if month in monthly["monthly_orders"].index
                        else "0"
                    ),
                }
            )
        month_rows.append(
            {
                "Month": "All Months",
                "Revenue": f"${orders['total_revenue']:,.2f}",
                "Orders": f"{orders['total_orders']:,}",
            }
        )
        st.dataframe(
            pd.DataFrame(month_rows),
            use_container_width=True,
            hide_index=True,
        )

        mc1, mc2 = st.columns(2)
        with mc1:
            st.info(
                "📈 Highest sales month: <b>"
                + str(monthly["highest_month"])
                + "</b> — "
                + f"${monthly['highest_revenue']:,.2f}"
            )
        with mc2:
            if monthly["lowest_month"] != monthly["highest_month"]:
                st.warning(
                    "📉 Lowest sales month: <b>"
                    + str(monthly["lowest_month"])
                    + "</b> — "
                    + f"${monthly['lowest_revenue']:,.2f}"
                )
    else:
        st.info("No monthly data available (check the Order Date column).")

    # Products
    st.markdown("### Top Products")
    top_products = products["top_products"]
    if not top_products.empty:
        disp = top_products.copy()
        disp["Revenue"] = disp["Revenue"].map(lambda v: f"${v:,.2f}")
        if "Quantity Sold" in disp.columns:
            disp["Quantity Sold"] = disp["Quantity Sold"].map(lambda v: f"{v:,.0f}")
        if "Orders" in disp.columns:
            disp["Orders"] = disp["Orders"].map(lambda v: f"{v:,}")
        st.dataframe(disp, use_container_width=True, hide_index=True)
        st.caption(
            "Best product: <b>" + str(products["best_product"])
            + "</b> (" + f"${products['best_revenue']:,.2f}" + ").  "
            "Lowest: <b>" + str(products["lowest_product"]) + "</b>."
        )
    else:
        st.info("No product data available.")

    # Cities
    st.markdown("### City Performance")
    city_revenue = cities["city_revenue"]
    if not city_revenue.empty:
        city_rows = []
        for city in city_revenue.index:
            city_rows.append(
                {
                    "City": city,
                    "Revenue": f"${float(city_revenue.loc[city]):,.2f}",
                    "Orders": (
                        f"{int(cities['city_orders'].loc[city]):,}"
                        if city in cities["city_orders"].index
                        else "0"
                    ),
                }
            )
        st.dataframe(pd.DataFrame(city_rows), use_container_width=True, hide_index=True)
        st.caption(
            "Highest-performing city: <b>" + str(cities["top_city"])
            + "</b> (" + f"${cities['top_city_revenue']:,.2f}" + ")."
        )
    else:
        st.info("No city data available.")

    # Recent records
    st.markdown("### Recent Sales Records")
    st.dataframe(df.tail(8), use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Page: Visualization
# ---------------------------------------------------------------------------

def render_visualization_page() -> None:
    st.subheader("Data Visualization")
    df = get_active_df()
    if df is None:
        st.info("Upload a dataset first on the Upload Sales Dataset page.")
        return

    if st.session_state.analysis is None:
        st.session_state.analysis = sales_analysis.compute_all_kpis(df)
        st.session_state.analysis["growth"] = sales_analysis.sales_growth(df)

    analysis = st.session_state.analysis
    monthly = analysis["monthly"]
    products = analysis["products"]
    cities = analysis["cities"]

    col1, col2 = st.columns(2)
    with col1:
        fig_monthly = visualizations.monthly_revenue_chart(monthly["monthly_revenue"])
        st.plotly_chart(fig_monthly, use_container_width=True)

    with col2:
        fig_products = visualizations.top_products_chart(products["top_products"])
        st.plotly_chart(fig_products, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig_cities = visualizations.city_revenue_chart(cities["city_revenue"])
        st.plotly_chart(fig_cities, use_container_width=True)

    with col4:
        fig_cat = visualizations.category_pie_chart(df)
        st.plotly_chart(fig_cat, use_container_width=True)

    st.markdown("---")
    col5, col6 = st.columns(2)
    with col5:
        fig_dist = visualizations.sales_distribution_chart(df)
        st.plotly_chart(fig_dist, use_container_width=True)
    with col6:
        fig_scatter = visualizations.quantity_vs_revenue_chart(df)
        st.plotly_chart(fig_scatter, use_container_width=True)


# ---------------------------------------------------------------------------
# Page: Business Insights
# ---------------------------------------------------------------------------

def render_insights_page() -> None:
    st.subheader("Business Insights")
    df = get_active_df()
    if df is None:
        st.info("Upload a dataset first on the Upload Sales Dataset page.")
        return

    if not st.session_state.insights:
        if st.session_state.analysis is None:
            st.session_state.analysis = sales_analysis.compute_all_kpis(df)
            st.session_state.analysis["growth"] = sales_analysis.sales_growth(df)
        st.session_state.insights = business_insights.generate_insights(
            df, st.session_state.analysis
        )

    st.markdown(
        "The insights below are generated automatically from your actual data — "
        "no hardcoded or placeholder statistics are used.",
        unsafe_allow_html=True,
    )

    badges = business_insights.insight_badges(df)
    if badges:
        badge_html = "".join(
            '<span style="background:#eef4fb;border:1px solid #d7dde4;'
            'color:#16324f;padding:4px 10px;border-radius:6px;font-size:0.85rem;'
            'margin-right:8px;display:inline-block;margin-bottom:6px;">'
            + b + "</span>"
            for b in badges
        )
        st.markdown('<div style="margin-bottom:16px;">' + badge_html + "</div>", unsafe_allow_html=True)

    for item in st.session_state.insights:
        st.markdown(insight_card(item), unsafe_allow_html=True)

    if st.button("🔄 Regenerate Insights", use_container_width=True, key="btn_regen_insights"):
        st.session_state.insights = business_insights.generate_insights(
            df, st.session_state.analysis or sales_analysis.compute_all_kpis(df)
        )
        push_success("Insights regenerated.")
        st.rerun()


# ---------------------------------------------------------------------------
# Page: Export & Reports
# ---------------------------------------------------------------------------

def render_export_page() -> None:
    st.subheader("Export & Reports")
    df = get_active_df()
    if df is None:
        st.info("Upload a dataset first on the Upload Sales Dataset page.")
        return

    if st.session_state.analysis is None:
        st.session_state.analysis = sales_analysis.compute_all_kpis(df)
        st.session_state.analysis["growth"] = sales_analysis.sales_growth(df)
        st.session_state.insights = business_insights.generate_insights(
            df, st.session_state.analysis
        )

    analysis = st.session_state.analysis
    monthly = analysis["monthly"]
    products = analysis["products"]
    cities = analysis["cities"]

    st.markdown("### Download Cleaned Dataset")
    st.caption("Export the cleaned dataset currently in memory.")
    cleaned_csv = report_generator.dataframe_to_csv_bytes(df)
    st.download_button(
        label="⬇️ Download Cleaned Dataset (CSV)",
        data=cleaned_csv,
        file_name="cleaned_sales_data.csv",
        mime="text/csv",
        use_container_width=True,
    )

    st.markdown("---")
    st.markdown("### Analysis Reports")

    col_x, col_y = st.columns(2)
    with col_x:
        st.markdown("#### Monthly Sales Report")
        st.caption("Revenue and order count per month.")
        if not monthly["monthly_revenue"].empty:
            monthly_csv = report_generator.monthly_report_bytes(
                monthly["monthly_revenue"], monthly["monthly_orders"]
            )
            st.download_button(
                label="⬇️ Download Monthly Report (CSV)",
                data=monthly_csv,
                file_name="monthly_sales_report.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("No monthly data available.")

    with col_y:
        st.markdown("#### Product Performance Report")
        st.caption("Top products by revenue, quantity, and orders.")
        if not products["top_products"].empty:
            product_csv = report_generator.product_report_bytes(products["top_products"])
            st.download_button(
                label="⬇️ Download Product Report (CSV)",
                data=product_csv,
                file_name="product_performance_report.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("No product data available.")

    col_z, col_w = st.columns(2)
    with col_z:
        st.markdown("#### City Performance Report")
        st.caption("Revenue and orders by city.")
        if not cities["city_revenue"].empty:
            city_csv = report_generator.city_report_bytes(
                cities["city_revenue"], cities["city_orders"]
            )
            st.download_button(
                label="⬇️ Download City Report (CSV)",
                data=city_csv,
                file_name="city_performance_report.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("No city data available.")

    with col_w:
        st.markdown("#### PDF Analysis Report")
        st.caption("Full report with KPIs, top products, cities, and insights.")
        try:
            pdf_path = report_generator.generate_pdf_report(
                df, analysis, st.session_state.insights
            )
            if pdf_path and os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    pdf_bytes = f.read()
                st.download_button(
                    label="⬇️ Download Analysis Report (PDF)",
                    data=pdf_bytes,
                    file_name=os.path.basename(pdf_path),
                    mime="application/pdf",
                    use_container_width=True,
                )
                push_success("PDF report generated.")
            else:
                st.info("PDF generation requires the reportlab library.")
        except Exception as exc:
            push_error("PDF generation failed: " + str(exc))

    st.markdown("---")
    st.markdown("### Charts")
    st.caption("Chart images can be saved directly from each chart's toolbar "
               "(hover over a chart and click the camera icon).")


# ---------------------------------------------------------------------------
# Page: Settings
# ---------------------------------------------------------------------------

def render_settings_page() -> None:
    st.subheader("Settings & Data Management")

    st.markdown("### Dataset Information")
    df = get_active_df()
    if df is not None:
        info_rows = []
        info_rows.append(
            {
                "Property": "Status",
                "Value": "Cleaned" if st.session_state.cleaned_df is not None else "Raw (uncleaned)",
            }
        )
        info_rows.append({"Property": "Rows", "Value": f"{len(df):,}"})
        info_rows.append({"Property": "Columns", "Value": str(df.shape[1])})
        info_rows.append({"Property": "Column Names", "Value": ", ".join(df.columns.tolist())})
        if st.session_state.cleaning_report:
            rep = st.session_state.cleaning_report
            info_rows.append(
                {
                    "Property": "Cleaning Strategy",
                    "Value": rep.get("missing_info", {}).get("strategy", "—"),
                }
            )
            info_rows.append(
                {
                    "Property": "Rows Removed in Cleaning",
                    "Value": str(rep["summary"]["rows_removed"]),
                }
            )
        st.dataframe(pd.DataFrame(info_rows), use_container_width=True, hide_index=True)
    else:
        st.info("No dataset loaded.")

    st.markdown("---")
    st.markdown("### Danger Zone")

    confirm = st.session_state.confirm_action

    def do_reset_analysis() -> None:
        st.session_state.analysis = None
        st.session_state.insights = []
        push_success("Analysis results reset. Re-open analysis pages to recompute.")

    def do_clear_data() -> None:
        st.session_state.raw_df = None
        st.session_state.cleaned_df = None
        st.session_state.cleaning_report = None
        st.session_state.analysis = None
        st.session_state.insights = []
        st.session_state.file_infos = []
        st.session_state.confirm_action = None
        push_success("All uploaded data cleared.")

    if confirm is None:
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔄 Reset Analysis Results", use_container_width=True, key="btn_reset"):
                st.session_state.confirm_action = ("reset", None)
                st.rerun()
        with c2:
            if st.button("🗑️ Clear Uploaded Data", use_container_width=True, key="btn_clear"):
                st.session_state.confirm_action = ("clear", None)
                st.rerun()
    else:
        action, _ = confirm
        if action == "reset":
            st.error("⚠️ Confirm: Reset all analysis results? This cannot be undone.")
        else:
            st.error("⚠️ Confirm: Clear all uploaded data? This cannot be undone.")
        col_yes, col_no = st.columns(2)
        with col_yes:
            if st.button("✅ Yes, proceed", type="primary", use_container_width=True, key="btn_confirm_yes"):
                if action == "reset":
                    do_reset_analysis()
                else:
                    do_clear_data()
                st.rerun()
        with col_no:
            if st.button("❌ Cancel", use_container_width=True, key="btn_confirm_no"):
                st.session_state.confirm_action = None
                st.rerun()

    st.markdown("---")
    st.markdown("### About")
    st.markdown(
        """
        **Sales Data Analysis Application**  
        Week 2 Internship Project  
        Built with Python, Pandas, NumPy, Plotly, and Streamlit.  
        Sample data is synthetic and provided for demonstration only.
        """
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    st.set_page_config(
        page_title="Sales Data Analysis",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    init_session_state()
    show_messages()

    # Apply custom CSS
    css = load_css()
    st.markdown("<style>" + css + "</style>", unsafe_allow_html=True)

    render_header()
    page = render_sidebar()

    if page == "Dashboard Overview":
        # Dashboard reuses analysis KPIs and the first chart
        st.subheader("Dashboard Overview")
        df = get_active_df()
        if df is None:
            st.info(
                "No dataset loaded yet. Go to **Upload Sales Dataset** to get started."
            )
            st.markdown(
                "Try the bundled sample data to explore all dashboard features instantly."
            )
        else:
            if st.session_state.analysis is None:
                st.session_state.analysis = sales_analysis.compute_all_kpis(df)
                st.session_state.analysis["growth"] = sales_analysis.sales_growth(df)
                st.session_state.insights = business_insights.generate_insights(
                    df, st.session_state.analysis
                )
            analysis = st.session_state.analysis
            orders = analysis["orders"]
            products = analysis["products"]
            cities = analysis["cities"]
            monthly = analysis["monthly"]

            st.markdown("### Key Metrics")
            dashboard_cards = [
                ("Total Revenue", f"${orders['total_revenue']:,.2f}", "primary"),
                ("Total Orders", f"{orders['total_orders']:,}", "primary"),
                ("Average Order Value", f"${orders['average_order_value']:,.2f}", "info"),
                ("Total Products", f"{products['total_products']:,}", "info"),
                ("Total Customers", f"{orders['unique_customers']:,}", "info"),
                ("Best Performing City", cities["top_city"] or "—", "success"),
            ]
            cols = st.columns(6)
            for col, (title, value, kind) in zip(cols, dashboard_cards):
                with col:
                    st.markdown(kpi_card(title, value, kind=kind), unsafe_allow_html=True)

            st.markdown("---")
            dcol1, dcol2 = st.columns(2)
            with dcol1:
                st.plotly_chart(
                    visualizations.monthly_revenue_chart(monthly["monthly_revenue"]),
                    use_container_width=True,
                )
            with dcol2:
                st.plotly_chart(
                    visualizations.top_products_chart(products["top_products"]),
                    use_container_width=True,
                )

            dcol3, dcol4 = st.columns(2)
            with dcol3:
                st.plotly_chart(
                    visualizations.city_revenue_chart(cities["city_revenue"]),
                    use_container_width=True,
                )
            with dcol4:
                if products["top_products"] is not None and not products["top_products"].empty:
                    top5 = products["top_products"].head(5)
                    st.markdown("#### Top 5 Selling Products")
                    st.dataframe(top5, use_container_width=True, hide_index=True)
                else:
                    st.info("No product data available.")

            st.markdown("---")
            st.markdown("### Recent Sales Records")
            st.dataframe(df.tail(10), use_container_width=True, hide_index=True)

    elif page == "Upload Sales Dataset":
        render_upload_page()
    elif page == "Data Cleaning":
        render_cleaning_page()
    elif page == "Sales Analysis":
        render_analysis_page()
    elif page == "Data Visualization":
        render_visualization_page()
    elif page == "Business Insights":
        render_insights_page()
    elif page == "Export & Reports":
        render_export_page()
    elif page == "Settings":
        render_settings_page()

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center; color:#8a97a8; font-size:0.85rem;'>"
        "Sales Data Analysis Application — Week 2 Internship Project"
        "</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
