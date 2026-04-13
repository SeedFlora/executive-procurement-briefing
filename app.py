"""Executive Procurement Briefing built with Streamlit."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

from utils import (
    SUMMARY_TABLE_TYPES,
    briefing_insight_cards,
    combine_procurement_spend_bundles,
    compact_item_quantity_figure,
    compact_region_figure,
    data_coverage_status,
    empty_procurement_spend_bundle,
    executive_narrative,
    format_compact_currency,
    format_compact_number,
    format_currency,
    format_number,
    format_percent,
    load_procurement_spend_csv,
    load_procurement_spend_workbook,
    procurement_spend_kpis,
    spotlight_card_html,
    to_csv_bytes,
    workbook_metadata_summary,
)


APP_TITLE = "Executive Procurement Briefing"
DEFAULT_WORKBOOK = "Procurement Analysis Sample-no-PV.xlsx"


st.set_page_config(page_title=APP_TITLE, page_icon="", layout="wide", initial_sidebar_state="collapsed")

st.markdown(
    """
    <style>
    .block-container {
        max-width: 1180px;
        padding-top: 1.35rem;
        padding-bottom: 2.6rem;
        margin: 0 auto;
    }
    h1, h2, h3 { letter-spacing: 0; }
    div[data-testid="stTabs"] button {
        font-weight: 720;
        color: #334155;
    }
    .hero {
        border: 1px solid #dbe7e3;
        border-radius: 8px;
        padding: 1.65rem 1.75rem;
        background: linear-gradient(135deg, #f8fbfa 0%, #ffffff 55%, #eef8f5 100%);
        box-shadow: 0 16px 38px rgba(15, 23, 42, 0.07);
        margin-bottom: 0.95rem;
    }
    .hero-kicker {
        color: #0f766e;
        font-size: 0.76rem;
        font-weight: 800;
        letter-spacing: 0;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }
    .hero-title {
        color: #111827;
        font-size: 2.45rem;
        font-weight: 820;
        line-height: 1.08;
        margin-bottom: 0.55rem;
    }
    .hero-subtitle {
        color: #374151;
        font-size: 1.03rem;
        max-width: 820px;
        line-height: 1.55;
    }
    .hero-interpretation {
        color: #475569;
        font-size: 0.94rem;
        margin-top: 0.7rem;
        max-width: 780px;
    }
    .badge-row {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.6rem;
        margin-top: 1.15rem;
    }
    .badge {
        display: flex;
        align-items: flex-start;
        justify-content: center;
        flex-direction: column;
        border: 1px solid #d1fae5;
        border-radius: 8px;
        background: #ffffff;
        color: #111827;
        padding: 0.55rem 0.7rem;
        min-height: 58px;
    }
    .briefing-badge {
        display: inline-flex;
        align-items: center;
        border: 1px solid #d1fae5;
        border-radius: 999px;
        background: #ffffff;
        color: #0f766e;
        font-size: 0.72rem;
        font-weight: 800;
        padding: 0.22rem 0.55rem;
        margin-left: 0.45rem;
        vertical-align: middle;
    }
    .chip-label {
        color: #64748b;
        font-size: 0.68rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0;
    }
    .chip-value {
        color: #0f766e;
        font-size: 0.84rem;
        font-weight: 780;
        margin-top: 0.15rem;
        overflow-wrap: anywhere;
    }
    .status-banner {
        border: 1px solid #e5e7eb;
        background: #f9fafb;
        border-radius: 8px;
        padding: 0.72rem 0.9rem;
        color: #374151;
        margin: 0.8rem 0 1rem 0;
        font-size: 0.92rem;
    }
    .metric-card {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        background: #ffffff;
        padding: 1rem 1rem 0.9rem 1rem;
        min-height: 136px;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.045);
    }
    .metric-label {
        color: #64748b;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0;
    }
    .metric-value {
        color: #111827;
        font-size: 2rem;
        font-weight: 840;
        line-height: 1.1;
        margin-top: 0.5rem;
        overflow-wrap: anywhere;
    }
    .metric-caption {
        color: #64748b;
        font-size: 0.8rem;
        line-height: 1.35;
        margin-top: 0.5rem;
    }
    .section-label {
        color: #0f766e;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0;
        margin-top: 0.2rem;
        margin-bottom: 0.12rem;
    }
    .narrative-card, .insight-card, .anatomy-card, .figure-card {
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        background: #ffffff;
        padding: 1rem;
        box-shadow: 0 8px 22px rgba(15, 23, 42, 0.04);
    }
    .narrative-card {
        font-size: 0.98rem;
        color: #374151;
        line-height: 1.6;
        background: #fbfefd;
    }
    .insight-card {
        min-height: 132px;
        border-left: 3px solid #0f766e;
        margin-bottom: 0.75rem;
    }
    .insight-marker {
        color: #0f766e;
        font-size: 0.7rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0;
        margin-bottom: 0.32rem;
    }
    .insight-title {
        color: #111827;
        font-weight: 820;
        font-size: 1.05rem;
        line-height: 1.24;
        margin-bottom: 0.35rem;
    }
    .insight-body {
        color: #4b5563;
        font-size: 0.9rem;
        line-height: 1.45;
    }
    .spotlight-card {
        border: 1px solid #ccfbf1;
        border-radius: 8px;
        padding: 1.08rem;
        min-height: 156px;
        box-shadow: 0 8px 22px rgba(15, 23, 42, 0.04);
    }
    .spotlight-topline {
        color: #475569;
        font-size: 0.78rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0;
    }
    .spotlight-value {
        font-size: 2.05rem;
        line-height: 1.08;
        font-weight: 820;
        margin-top: 0.55rem;
    }
    .spotlight-caption {
        color: #475569;
        font-size: 0.9rem;
        line-height: 1.45;
        margin-top: 0.6rem;
    }
    .caption {
        color: #64748b;
        font-size: 0.82rem;
        line-height: 1.4;
        margin-top: -0.28rem;
        margin-bottom: 0.65rem;
    }
    .subtle-divider {
        border-top: 1px solid #e5e7eb;
        margin: 1.05rem 0;
    }
    .mini-note {
        color: #64748b;
        font-size: 0.78rem;
        line-height: 1.35;
        margin-top: 0.25rem;
    }
    @media (max-width: 760px) {
        .badge-row { grid-template-columns: 1fr; }
        .hero-title { font-size: 2rem; }
        .metric-value { font-size: 1.55rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def cached_default_workbook(path: str, modified_time: float):
    """Load the default workbook with cache invalidation by modified time."""
    del modified_time
    return load_procurement_spend_workbook(path, Path(path).name)


@st.cache_data(show_spinner=False)
def cached_excel_upload(file_name: str, file_bytes: bytes):
    """Load an uploaded Excel workbook."""
    return load_procurement_spend_workbook(BytesIO(file_bytes), file_name)


@st.cache_data(show_spinner=False)
def cached_csv_upload(file_name: str, file_bytes: bytes):
    """Load an uploaded CSV as a summary-style sheet."""
    return load_procurement_spend_csv(BytesIO(file_bytes), file_name)


def choose_data_source() -> tuple[dict, list[dict[str, str]], str]:
    """Choose uploaded data, default workbook, or an empty non-fabricated fallback."""
    with st.sidebar:
        st.header("Source")
        st.caption("Upload a workbook to override the default file.")
        uploaded_files = st.file_uploader(
            "Excel or CSV",
            type=["xlsx", "csv"],
            accept_multiple_files=True,
            help="Excel workbooks are scanned sheet by sheet. CSV files are treated as semi-structured summary sheets.",
        )

    messages: list[dict[str, str]] = []
    if uploaded_files:
        excel_files = [file for file in uploaded_files if file.name.lower().endswith(".xlsx")]
        csv_files = [file for file in uploaded_files if file.name.lower().endswith(".csv")]

        if excel_files:
            if len(excel_files) > 1:
                messages.append({"level": "warning", "message": "Multiple Excel files uploaded. Using the first workbook."})
            try:
                bundle, load_messages = cached_excel_upload(excel_files[0].name, excel_files[0].getvalue())
                messages.extend(load_messages)
                return bundle, messages, excel_files[0].name
            except Exception as exc:
                messages.append({"level": "error", "message": f"Could not load {excel_files[0].name}: {exc}"})

        if csv_files:
            bundles = []
            for file in csv_files:
                try:
                    bundle, load_messages = cached_csv_upload(file.name, file.getvalue())
                    bundles.append(bundle)
                    messages.extend(load_messages)
                except Exception as exc:
                    messages.append({"level": "error", "message": f"Could not load {file.name}: {exc}"})
            if bundles:
                return combine_procurement_spend_bundles(bundles, "Uploaded CSV summaries"), messages, "Uploaded CSV summaries"

    default_path = Path(DEFAULT_WORKBOOK)
    if default_path.exists():
        try:
            bundle, load_messages = cached_default_workbook(str(default_path), default_path.stat().st_mtime)
            messages.extend(load_messages)
            return bundle, messages, DEFAULT_WORKBOOK
        except Exception as exc:
            messages.append({"level": "error", "message": f"Could not load {DEFAULT_WORKBOOK}: {exc}"})

    messages.append(
        {
            "level": "warning",
            "message": f"{DEFAULT_WORKBOOK} was not found. No synthetic procurement data was generated.",
        }
    )
    return empty_procurement_spend_bundle("No workbook loaded"), messages, "No workbook loaded"


def metric_card(label: str, value: str, caption: str, accent: str = "#0f766e") -> None:
    """Render a custom metric card."""
    st.markdown(
        f"""
        <div class="metric-card" style="border-top:3px solid {accent};">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(kicker: str, title: str, caption: str = "") -> None:
    """Render a compact section header."""
    st.markdown(f'<div class="section-label">{kicker}</div>', unsafe_allow_html=True)
    st.subheader(title)
    if caption:
        st.markdown(f'<div class="caption">{caption}</div>', unsafe_allow_html=True)


def render_hero(bundle: dict, source_label: str, kpis: dict[str, float]) -> None:
    """Render the premium top briefing hero."""
    metadata = workbook_metadata_summary(bundle)
    total_invoice = format_compact_currency(kpis["Total Invoice"])
    coverage = data_coverage_status(bundle)
    summary = (
        f"Visible workbook summaries show {total_invoice} in detected invoice value, "
        f"{format_compact_number(kpis['Total Item Quantity'])} aggregate item quantity, and {metadata['summary_table_count']} usable summary table(s)."
        if metadata["summary_table_count"]
        else "No usable procurement summary table has been extracted yet. Upload a workbook or check the source file."
    )
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-kicker">Procurement Summary Intelligence</div>
            <div class="hero-title">{APP_TITLE}</div>
            <div class="hero-subtitle">{summary}</div>
            <div class="hero-interpretation">Best interpretation: this workbook is a summary briefing source, not a transaction-level procurement system.</div>
            <div class="badge-row">
                <span class="badge"><span class="chip-label">Source</span><span class="chip-value">{source_label}</span></span>
                <span class="badge"><span class="chip-label">Workbook Type</span><span class="chip-value">{metadata['workbook_type']}</span></span>
                <span class="badge"><span class="chip-label">Scope</span><span class="chip-value">{coverage}</span></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_compact_status(bundle: dict, messages: list[dict[str, str]]) -> None:
    """Show one compact banner and keep technical noise in an expander."""
    metadata = workbook_metadata_summary(bundle)
    st.markdown(
        f"""
        <div class="status-banner">
            <strong>Workbook scan complete.</strong>
            {metadata['summary_table_count']} summary table(s) extracted from {metadata['sheet_count']} detected sheet(s);
            {metadata['hidden_sheet_count']} hidden sheet(s) were accessible for inspection.
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.expander("Technical note", expanded=False):
        st.write(
            "This workbook appears to be a BI sample file. The visible workbook cells provide limited summaries; richer detail may live in Power Pivot, pivot caches, or an embedded model that is not fully available in Python-only deployments."
        )
        for item in messages:
            st.write(f"{item.get('level', 'info').upper()}: {item.get('message', '')}")


def display_dataframe(frame: pd.DataFrame, empty_message: str, height: int = 260) -> None:
    """Display a dataframe with a clean empty state."""
    if frame is None or frame.empty:
        st.info(empty_message)
    else:
        st.dataframe(frame, width="stretch", height=height)


def render_kpi_grid(bundle: dict, kpis: dict[str, float]) -> None:
    """Render the 2x2 executive KPI section."""
    coverage = data_coverage_status(bundle)
    coverage_value = "Aggregate Summary" if coverage == "Aggregate summary only" else coverage
    cols = st.columns(4)
    with cols[0]:
        metric_card("Total Invoice", format_currency(kpis["Total Invoice"]), "Detected invoice summary", "#0f766e")
    with cols[1]:
        metric_card("Item Quantity", format_number(kpis["Total Item Quantity"]), "Aggregate summary", "#0f766e")
    with cols[2]:
        metric_card("Summary Tables", format_number(kpis["Detected Summary Tables"]), "Accessible workbook cells", "#64748b")
    with cols[3]:
        metric_card("Scope of Visibility", coverage_value, "Not PO- or supplier-level", "#b45309")


def render_insight_cards(bundle: dict, kpis: dict[str, float]) -> None:
    """Render the polished 'What stands out' cards."""
    cards = briefing_insight_cards(bundle, kpis)
    columns = st.columns(2)
    for index, card in enumerate(cards):
        with columns[index % 2]:
            st.markdown(
                f"""
                <div class="insight-card">
                    <div class="insight-marker">{card['label']}</div>
                    <div class="insight-title">{card['headline']}</div>
                    <div class="insight-body">{card['body']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_workbook_anatomy(bundle: dict) -> None:
    """Render workbook structure in business language."""
    metadata = workbook_metadata_summary(bundle)
    table_types = ", ".join(metadata["table_types"]) if metadata["table_types"] else "None detected"
    st.markdown(
        f"""
        <div class="anatomy-card">
            <div class="section-label">Workbook Structure</div>
            <strong>{metadata['workbook_type']} detected</strong>
            <p style="color:#4b5563; line-height:1.55; margin-top:0.55rem;">
            {metadata['sheet_count']} sheet(s) are visible to Python, including {metadata['hidden_sheet_count']} hidden sheet(s).
            Extracted summary types: {table_types}. The workbook is best suited for executive briefing, not supplier- or PO-level analysis.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_primary_visual(bundle: dict) -> None:
    """Render a meaningful primary visual or spotlight for low cardinality."""
    regional = bundle["regional_spend"]
    item_quantity = bundle["item_quantity"]

    section_header(
        "Primary Signal",
        "Visible Spend Footprint",
        "A compact view of the spend summary actually exposed by the workbook.",
    )
    left, right = st.columns([1, 1])
    with left:
        if regional.empty:
            st.info("No region-level invoice summary was detected.")
        elif len(regional) == 1:
            region = regional.iloc[0]
            st.markdown(
                spotlight_card_html(
                    "Region spotlight",
                    str(region["Region"]),
                    f"{format_currency(region['Total_Invoice'])} invoice value, equal to {format_percent(region['Share_of_Total'])} of visible regional spend.",
                    badge="Visible region",
                    tone="green",
                ),
                unsafe_allow_html=True,
            )
        else:
            st.plotly_chart(compact_region_figure(regional), width="stretch", key="briefing_region_compact")

    with right:
        if regional.empty:
            st.info("No contribution visual is available.")
        else:
            st.plotly_chart(compact_region_figure(regional), width="stretch", key="briefing_region_support")

    if not item_quantity.empty and len(item_quantity) == 1:
        item = item_quantity.iloc[0]
        st.markdown(
            spotlight_card_html(
                "Volume context",
                format_number(item["Quantity"]),
                "The workbook exposes quantity as one aggregate summary rather than item-level detail.",
                badge="Aggregate only",
                tone="slate",
            ),
            unsafe_allow_html=True,
        )


def executive_briefing_tab(bundle: dict, kpis: dict[str, float]) -> None:
    """Render the hero briefing tab."""
    section_header("Executive Briefing", "Briefing Snapshot")
    render_kpi_grid(bundle, kpis)

    st.markdown('<div class="subtle-divider"></div>', unsafe_allow_html=True)
    section_header("Readout", "Executive Summary")
    st.markdown(f'<div class="narrative-card">{executive_narrative(bundle, kpis)}</div>', unsafe_allow_html=True)

    st.markdown('<div class="subtle-divider"></div>', unsafe_allow_html=True)
    section_header("Signals", "What Stands Out")
    render_insight_cards(bundle, kpis)

    st.markdown('<div class="subtle-divider"></div>', unsafe_allow_html=True)
    render_primary_visual(bundle)

    st.markdown('<div class="subtle-divider"></div>', unsafe_allow_html=True)
    render_workbook_anatomy(bundle)


def key_figures_tab(bundle: dict, kpis: dict[str, float]) -> None:
    """Render compact metrics, charts, and cleaned figure tables."""
    regional = bundle["regional_spend"]
    item_quantity = bundle["item_quantity"]

    section_header("Key Figures", "Core Extracts", "Compact figures from the workbook cells available to Python.")
    invoice_per_unit = (
        kpis["Total Invoice"] / kpis["Total Item Quantity"]
        if kpis["Total Item Quantity"] and not pd.isna(kpis["Total Invoice"])
        else pd.NA
    )
    cols = st.columns(3)
    with cols[0]:
        metric_card("Invoice per Unit", format_currency(invoice_per_unit), "Summary-derived ratio", "#64748b")
    with cols[1]:
        metric_card("Region Rows", format_number(len(regional)), "Visible region split", "#0f766e")
    with cols[2]:
        metric_card("Item Rows", format_number(len(item_quantity)), "Visible quantity split", "#0f766e")

    st.markdown('<div class="subtle-divider"></div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        section_header("Spend", "Region Contribution")
        if regional.empty:
            st.info("No regional spend table was extracted.")
        elif len(regional) == 1:
            row = regional.iloc[0]
            st.markdown(
                spotlight_card_html(
                    "Detected region",
                    str(row["Region"]),
                    f"{format_percent(row['Share_of_Total'])} of detected invoice value.",
                    badge=format_compact_currency(row["Total_Invoice"]),
                    tone="green",
                ),
                unsafe_allow_html=True,
            )
            st.plotly_chart(compact_region_figure(regional), width="stretch", key="key_region_single")
            st.markdown('<div class="mini-note">Single-category chart shown as a compact contribution marker.</div>', unsafe_allow_html=True)
        else:
            st.plotly_chart(compact_region_figure(regional), width="stretch", key="key_region_multi")
        if regional.empty:
            st.info("No regional table available.")
        else:
            st.dataframe(
                regional[["Region", "Total_Invoice", "Share_of_Total", "Source_Sheet"]],
                width="stretch",
                height=150,
                hide_index=True,
                column_config={
                    "Total_Invoice": st.column_config.NumberColumn("Invoice", format="$%.0f"),
                    "Share_of_Total": st.column_config.ProgressColumn("Share", format="%.1f%%", min_value=0, max_value=1),
                    "Source_Sheet": "Sheet",
                },
            )

    with right:
        section_header("Volume", "Quantity Summary")
        if item_quantity.empty:
            st.info("No item quantity summary was extracted.")
        elif len(item_quantity) == 1:
            row = item_quantity.iloc[0]
            st.markdown(
                spotlight_card_html(
                    "Detected quantity",
                    format_compact_number(row["Quantity"]),
                    "Single aggregate item quantity row exposed by the workbook.",
                    badge="Aggregate",
                    tone="slate",
                ),
                unsafe_allow_html=True,
            )
            st.plotly_chart(compact_item_quantity_figure(item_quantity), width="stretch", key="key_qty_single")
            st.markdown('<div class="mini-note">Quantity is available as one aggregate row, not as item-level detail.</div>', unsafe_allow_html=True)
        else:
            st.plotly_chart(compact_item_quantity_figure(item_quantity), width="stretch", key="key_qty_multi")
        if item_quantity.empty:
            st.info("No item quantity table available.")
        else:
            st.dataframe(
                item_quantity[["Item", "Quantity", "Share_of_Total", "Source_Sheet"]],
                width="stretch",
                height=150,
                hide_index=True,
                column_config={
                    "Quantity": st.column_config.NumberColumn("Quantity", format="%.0f"),
                    "Share_of_Total": st.column_config.ProgressColumn("Share", format="%.1f%%", min_value=0, max_value=1),
                    "Source_Sheet": "Sheet",
                },
            )

    st.caption("Only visible workbook-cell summaries are used. No trends, suppliers, or transactions are inferred.")


def data_notes_tab(bundle: dict, messages: list[dict[str, str]]) -> None:
    """Render workbook notes, parser assumptions, and extracted tables."""
    metadata = workbook_metadata_summary(bundle)
    section_header("Data Notes", "Structure and Extraction")
    st.markdown(
        f"""
        <div class="narrative-card">
            <strong>Scope:</strong> {metadata['summary_table_count']} summary table(s) were extracted from visible workbook cells.
            The app does not claim supplier, PO, invoice-line, trend, or item-level detail unless those rows are present.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="subtle-divider"></div>', unsafe_allow_html=True)
    left, right = st.columns([1, 1])
    with left:
        section_header("Workbook", "Sheet Inventory")
        display_dataframe(bundle.get("sheets", pd.DataFrame()), "No sheets were detected.", height=220)
    with right:
        section_header("Extraction", "Summary Index")
        table_rows = [
            {
                "Table": table["name"],
                "Type": SUMMARY_TABLE_TYPES.get(table["type"], table["type"]),
                "Sheet": table["sheet"],
                "Rows": len(table["data"]),
                "Columns": len(table["data"].columns),
            }
            for table in bundle.get("tables", [])
        ]
        display_dataframe(pd.DataFrame(table_rows), "No summary tables were detected.", height=220)

    st.markdown('<div class="subtle-divider"></div>', unsafe_allow_html=True)
    with st.expander("Clean extracted tables", expanded=True):
        tables = bundle.get("tables", [])
        extracted_options = ["Regional Spend", "Item Quantity"] + [table["name"] for table in tables]
        selected = st.selectbox("Select extracted table", extracted_options)
        if selected == "Regional Spend":
            selected_frame = bundle["regional_spend"]
        elif selected == "Item Quantity":
            selected_frame = bundle["item_quantity"]
        else:
            selected_frame = next((table["data"] for table in tables if table["name"] == selected), pd.DataFrame())
        display_dataframe(selected_frame, "The selected extracted table is empty.", height=220)
        st.download_button(
            "Download selected table",
            data=to_csv_bytes(selected_frame),
            file_name=f"{selected.lower().replace(' ', '_')}.csv",
            mime="text/csv",
            disabled=selected_frame.empty,
        )

    with st.expander("Parser assumptions", expanded=False):
        st.write(
            "The parser scans accessible worksheets, looks for likely summary headers, removes grand-total duplicates where possible, and keeps scalar summaries such as aggregate item quantity."
        )
        st.write("It avoids generating artificial regions, suppliers, transactions, categories, or time-series values.")

    with st.expander("Raw sheet preview", expanded=False):
        raw_sheets = bundle.get("raw_sheets", {})
        if raw_sheets:
            sheet_name = st.selectbox("Sheet", list(raw_sheets.keys()))
            display_dataframe(raw_sheets[sheet_name], "This sheet is empty.", height=220)
        else:
            st.info("No raw sheet previews are available.")

    with st.expander("Load and extraction messages", expanded=False):
        for item in messages:
            st.write(f"{item.get('level', 'info').upper()}: {item.get('message', '')}")

    st.markdown(
        """
        <div class="status-banner">
            <strong>Attribution:</strong> the workbook info sheet states that the file and related data are provided by obviEnce for sample BI demonstration use.
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Run the executive briefing app."""
    bundle, messages, source_label = choose_data_source()
    kpis = procurement_spend_kpis(bundle)

    render_hero(bundle, source_label, kpis)
    render_compact_status(bundle, messages)

    tabs = st.tabs(["Executive Briefing", "Key Figures", "Data Notes"])
    with tabs[0]:
        executive_briefing_tab(bundle, kpis)
    with tabs[1]:
        key_figures_tab(bundle, kpis)
    with tabs[2]:
        data_notes_tab(bundle, messages)


if __name__ == "__main__":
    main()
