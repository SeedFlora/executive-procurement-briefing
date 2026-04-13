"""Utility functions for the Procurement & Inventory Performance Dashboard."""

from __future__ import annotations

from pathlib import Path
from typing import Any
import re

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


DATASET_KEYS = ["suppliers", "items", "po", "grn", "inventory", "kpis", "dashboard"]
CORE_DATASETS = {"suppliers", "items", "po", "grn", "inventory"}

DATASET_LABELS = {
    "suppliers": "Supplier Master",
    "items": "Item Master",
    "po": "PO Transactions",
    "grn": "GRN / Receipts",
    "inventory": "Inventory Movements",
    "kpis": "KPI Summaries",
    "dashboard": "Dashboard Sheet",
}

SHEET_CANDIDATES = {
    "suppliers": ["Master_Suppliers", "Suppliers", "Supplier_Master", "Vendors"],
    "items": ["Master_Items", "Items", "Item_Master", "Products", "Materials"],
    "po": ["Transactions_PO", "PO", "Purchase_Orders", "PO_Transactions", "Purchase Orders"],
    "grn": ["Transactions_GRN", "GRN", "Goods_Receipts", "Receipts", "GRN_Transactions"],
    "inventory": ["Inventory_Movements", "Inventory", "Stock_Movements", "Inventory Transactions"],
    "kpis": ["KPIs_Summaries", "KPI_Summaries", "KPIs", "Summary"],
    "dashboard": ["Dashboard", "Dashboard_Data"],
}

CANONICAL_COLUMNS = {
    "suppliers": ["Supplier_ID", "Supplier_Name", "Category", "Country", "Payment_Terms"],
    "items": ["SKU", "Item_Name", "Item_Category", "Unit_Cost", "Reorder_Point", "Safety_Stock"],
    "po": [
        "PO_ID",
        "PO_Date",
        "Supplier_ID",
        "Supplier_Name",
        "SKU",
        "Item_Name",
        "Qty_Ordered",
        "Unit_Price",
        "Expected_Receipt_Date",
        "PO_Status",
    ],
    "grn": ["GRN_ID", "PO_ID", "Receipt_Date", "Supplier_ID", "SKU", "Qty_Received", "Qty_Rejected"],
    "inventory": ["Movement_ID", "Movement_Date", "SKU", "Movement_Type", "Qty", "Unit_Cost"],
    "kpis": [],
    "dashboard": [],
}

REQUIRED_COLUMNS = {
    "suppliers": ["Supplier_ID", "Supplier_Name"],
    "items": ["SKU", "Item_Name"],
    "po": ["PO_ID", "PO_Date", "Qty_Ordered", "Unit_Price"],
    "grn": ["PO_ID", "Receipt_Date", "Qty_Received"],
    "inventory": ["Movement_Date", "SKU", "Movement_Type", "Qty"],
}

DATE_COLUMNS = {
    "po": ["PO_Date", "Expected_Receipt_Date"],
    "grn": ["Receipt_Date"],
    "inventory": ["Movement_Date"],
}

NUMERIC_COLUMNS = {
    "items": ["Unit_Cost", "Reorder_Point", "Safety_Stock"],
    "po": ["Qty_Ordered", "Unit_Price"],
    "grn": ["Qty_Received", "Qty_Rejected"],
    "inventory": ["Qty", "Unit_Cost"],
}

COLUMN_SYNONYMS = {
    "suppliers": {
        "Supplier_ID": ["Supplier_ID", "SupplierID", "Supplier Code", "Vendor_ID", "Vendor Code"],
        "Supplier_Name": ["Supplier_Name", "Supplier", "Supplier Name", "Vendor", "Vendor_Name"],
        "Category": ["Category", "Supplier_Category", "Supplier Type", "Procurement Category"],
        "Country": ["Country", "Supplier_Country", "Market", "Region"],
        "Payment_Terms": ["Payment_Terms", "Payment Terms", "Terms", "Credit Terms"],
    },
    "items": {
        "SKU": ["SKU", "Item_Code", "Item ID", "Product_Code", "Part_Number", "Material Code"],
        "Item_Name": ["Item_Name", "Item", "Description", "Product_Name", "Material_Name"],
        "Item_Category": ["Item_Category", "Item Category", "Product_Category", "Category"],
        "Unit_Cost": ["Unit_Cost", "Cost", "Standard_Cost", "Average_Cost", "Unit Cost"],
        "Reorder_Point": ["Reorder_Point", "Reorder Level", "Min Stock", "Minimum Stock"],
        "Safety_Stock": ["Safety_Stock", "Safety Stock", "Buffer_Stock", "Buffer Stock"],
    },
    "po": {
        "PO_ID": ["PO_ID", "PO Number", "PO_No", "Purchase_Order", "Purchase Order Number", "Order_ID"],
        "PO_Date": ["PO_Date", "PO Date", "Order_Date", "Purchase_Order_Date", "Date"],
        "Supplier_ID": ["Supplier_ID", "SupplierID", "Vendor_ID", "Vendor Code", "Supplier Code"],
        "Supplier_Name": ["Supplier_Name", "Supplier", "Vendor", "Vendor_Name"],
        "SKU": ["SKU", "Item_Code", "Item ID", "Product_Code", "Part_Number", "Material Code"],
        "Item_Name": ["Item_Name", "Item", "Description", "Product_Name", "Material_Name"],
        "Qty_Ordered": ["Qty_Ordered", "Quantity Ordered", "Ordered_Qty", "Order_Qty", "Quantity", "Qty"],
        "Unit_Price": ["Unit_Price", "Unit Price", "Price", "PO_Unit_Price", "Purchase_Price"],
        "Expected_Receipt_Date": [
            "Expected_Receipt_Date",
            "Expected Delivery Date",
            "Promised_Date",
            "Due_Date",
            "Required_Date",
        ],
        "PO_Status": ["PO_Status", "Status", "Order_Status", "Purchase_Order_Status"],
    },
    "grn": {
        "GRN_ID": ["GRN_ID", "GRN Number", "Goods_Receipt_ID", "Receipt_ID", "Receipt Number"],
        "PO_ID": ["PO_ID", "PO Number", "PO_No", "Purchase_Order", "Purchase Order Number", "Order_ID"],
        "Receipt_Date": ["Receipt_Date", "Received_Date", "Goods_Receipt_Date", "GRN_Date", "Actual_Delivery_Date"],
        "Supplier_ID": ["Supplier_ID", "SupplierID", "Vendor_ID", "Vendor Code", "Supplier Code"],
        "SKU": ["SKU", "Item_Code", "Item ID", "Product_Code", "Part_Number", "Material Code"],
        "Qty_Received": ["Qty_Received", "Quantity Received", "Received_Qty", "Receipt_Qty"],
        "Qty_Rejected": ["Qty_Rejected", "Rejected_Qty", "Reject_Qty", "Defective_Qty"],
    },
    "inventory": {
        "Movement_ID": ["Movement_ID", "Transaction_ID", "Txn_ID", "Inventory_Transaction_ID"],
        "Movement_Date": ["Movement_Date", "Transaction_Date", "Inventory_Date", "Date"],
        "SKU": ["SKU", "Item_Code", "Item ID", "Product_Code", "Part_Number", "Material Code"],
        "Movement_Type": ["Movement_Type", "Movement Type", "Type", "In_Out", "Transaction_Type"],
        "Qty": ["Qty", "Quantity", "Movement_Qty", "Stock_Qty"],
        "Unit_Cost": ["Unit_Cost", "Unit Cost", "Cost", "Average_Cost", "Standard_Cost"],
    },
}

SAMPLE_FILES = {
    "suppliers": "suppliers.csv",
    "items": "items.csv",
    "po": "po_transactions.csv",
    "grn": "grn_transactions.csv",
    "inventory": "inventory_movements.csv",
}

COLOR_SEQUENCE = ["#0f766e", "#64748b", "#f59e0b", "#dc2626", "#475569"]


def message(level: str, text: str) -> dict[str, str]:
    """Return a Streamlit-friendly message payload."""
    return {"level": level, "message": text}


def normalize_token(value: Any) -> str:
    """Normalize sheet and column labels for tolerant matching."""
    text = "" if value is None else str(value)
    text = re.sub(r"[^a-z0-9]+", "_", text.strip().lower())
    return re.sub(r"_+", "_", text).strip("_")


def _column_lookup(dataset_key: str) -> dict[str, str]:
    lookup: dict[str, str] = {}
    for canonical in CANONICAL_COLUMNS.get(dataset_key, []):
        lookup[normalize_token(canonical)] = canonical
    for canonical, variants in COLUMN_SYNONYMS.get(dataset_key, {}).items():
        for variant in variants:
            lookup[normalize_token(variant)] = canonical
    return lookup


def _coalesce_duplicate_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Coalesce duplicate columns created by synonym mapping."""
    result = pd.DataFrame(index=df.index)
    for col in df.columns:
        if col in result.columns:
            result[col] = result[col].combine_first(df[col])
        else:
            result[col] = df[col]
    return result


def empty_dataset(dataset_key: str) -> pd.DataFrame:
    """Create an empty DataFrame with canonical columns for a dataset."""
    return pd.DataFrame(columns=CANONICAL_COLUMNS.get(dataset_key, []))


def create_empty_datasets() -> dict[str, pd.DataFrame]:
    """Create the full dashboard data dictionary with empty frames."""
    return {key: empty_dataset(key) for key in DATASET_KEYS}


def normalize_columns(df: pd.DataFrame, dataset_key: str) -> pd.DataFrame:
    """Map likely column-name variants to canonical dashboard fields."""
    if df is None or df.empty:
        return empty_dataset(dataset_key)

    cleaned = df.copy().dropna(axis=0, how="all")
    cleaned = cleaned.loc[:, ~cleaned.columns.astype(str).str.match(r"^Unnamed", na=False)]
    lookup = _column_lookup(dataset_key)
    cleaned = cleaned.rename(columns={col: lookup.get(normalize_token(col), str(col).strip()) for col in cleaned.columns})
    return _coalesce_duplicate_columns(cleaned)


def standardize_dataset(df: pd.DataFrame, dataset_key: str) -> pd.DataFrame:
    """Normalize, type-clean, and order columns for one dataset."""
    cleaned = normalize_columns(df, dataset_key)

    for col in CANONICAL_COLUMNS.get(dataset_key, []):
        if col not in cleaned.columns:
            cleaned[col] = np.nan

    for col in DATE_COLUMNS.get(dataset_key, []):
        if col in cleaned.columns:
            cleaned[col] = pd.to_datetime(cleaned[col], errors="coerce")

    for col in NUMERIC_COLUMNS.get(dataset_key, []):
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    for col in cleaned.columns:
        if col not in DATE_COLUMNS.get(dataset_key, []) and col not in NUMERIC_COLUMNS.get(dataset_key, []):
            cleaned[col] = cleaned[col].map(lambda value: value.strip() if isinstance(value, str) else value)

    expected = CANONICAL_COLUMNS.get(dataset_key, [])
    extra = [col for col in cleaned.columns if col not in expected]
    return cleaned[expected + extra] if expected else cleaned


def detect_sheet_map(sheet_names: list[str]) -> dict[str, str | None]:
    """Detect expected workbook sheets from available sheet names."""
    normalized_sheet_names = {normalize_token(name): name for name in sheet_names}
    detected: dict[str, str | None] = {}

    for key, candidates in SHEET_CANDIDATES.items():
        detected[key] = None
        for candidate in candidates:
            normalized = normalize_token(candidate)
            if normalized in normalized_sheet_names:
                detected[key] = normalized_sheet_names[normalized]
                break
        if detected[key]:
            continue

        candidate_tokens = [normalize_token(candidate) for candidate in candidates]
        for sheet_norm, sheet_original in normalized_sheet_names.items():
            if any(token in sheet_norm or sheet_norm in token for token in candidate_tokens):
                detected[key] = sheet_original
                break

    return detected


def load_excel_workbook(source: Any) -> tuple[dict[str, pd.DataFrame], list[dict[str, str]]]:
    """Load and standardize a procurement workbook."""
    datasets = create_empty_datasets()
    messages: list[dict[str, str]] = []

    excel_file = pd.ExcelFile(source, engine="openpyxl")
    sheet_map = detect_sheet_map(excel_file.sheet_names)

    for key in DATASET_KEYS:
        sheet_name = sheet_map.get(key)
        if not sheet_name:
            level = "warning" if key in CORE_DATASETS else "info"
            messages.append(
                message(
                    level,
                    f"{DATASET_LABELS[key]} sheet was not found. The dashboard will use an empty fallback.",
                )
            )
            continue

        raw = pd.read_excel(excel_file, sheet_name=sheet_name)
        datasets[key] = standardize_dataset(raw, key)
        if datasets[key].empty:
            messages.append(message("warning", f"{sheet_name} was detected but contains no usable rows."))

    return datasets, messages


def load_csv_dataset(source: Any, dataset_key: str) -> tuple[pd.DataFrame, list[dict[str, str]]]:
    """Load a CSV file and map it to one dashboard dataset."""
    try:
        raw = pd.read_csv(source)
    except UnicodeDecodeError:
        if hasattr(source, "seek"):
            source.seek(0)
        raw = pd.read_csv(source, encoding="latin1")

    return standardize_dataset(raw, dataset_key), [
        message("info", f"CSV loaded as {DATASET_LABELS.get(dataset_key, dataset_key)}.")
    ]


def load_sample_data(sample_dir: str | Path = "sample_data") -> tuple[dict[str, pd.DataFrame], list[dict[str, str]]]:
    """Load bundled sample CSV data, falling back to tiny in-memory data if absent."""
    sample_path = Path(sample_dir)
    datasets = create_empty_datasets()
    messages = [message("info", "Using bundled sample data for portfolio/demo mode.")]

    if sample_path.exists():
        for key, filename in SAMPLE_FILES.items():
            file_path = sample_path / filename
            if file_path.exists():
                datasets[key] = standardize_dataset(pd.read_csv(file_path), key)

    if all(datasets[key].empty for key in SAMPLE_FILES):
        fallback = {
            "suppliers": pd.DataFrame([["S001", "Demo Supplier", "General", "USA", "Net 30"]], columns=CANONICAL_COLUMNS["suppliers"]),
            "items": pd.DataFrame([["SKU-1", "Demo Item", "General", 10, 25, 10]], columns=CANONICAL_COLUMNS["items"]),
            "po": pd.DataFrame([["PO-1", "2025-01-01", "S001", "Demo Supplier", "SKU-1", "Demo Item", 100, 10, "2025-01-10", "Closed"]], columns=CANONICAL_COLUMNS["po"]),
            "grn": pd.DataFrame([["GRN-1", "PO-1", "2025-01-09", "S001", "SKU-1", 95, 1]], columns=CANONICAL_COLUMNS["grn"]),
            "inventory": pd.DataFrame([["MOV-1", "2025-01-01", "SKU-1", "IN", 100, 10], ["MOV-2", "2025-01-15", "SKU-1", "OUT", 30, 10]], columns=CANONICAL_COLUMNS["inventory"]),
        }
        for key, frame in fallback.items():
            datasets[key] = standardize_dataset(frame, key)
        messages.append(message("warning", "Sample CSV files were not found, so demo data was generated in memory."))

    return datasets, messages


def validate_datasets(datasets: dict[str, pd.DataFrame]) -> list[dict[str, str]]:
    """Validate key fields and return non-blocking data quality messages."""
    messages: list[dict[str, str]] = []
    for key in CORE_DATASETS:
        frame = datasets.get(key, empty_dataset(key))
        if frame.empty:
            messages.append(message("warning", f"{DATASET_LABELS[key]} has no rows. Related KPIs will be limited."))
            continue

        for col in REQUIRED_COLUMNS.get(key, []):
            if col not in frame.columns or frame[col].dropna().empty:
                messages.append(
                    message(
                        "warning",
                        f"{DATASET_LABELS[key]} is missing usable values for '{col}'. Some calculations may be unavailable.",
                    )
                )
    return messages


def _safe_divide(numerator: float, denominator: float) -> float:
    if denominator in (0, None) or pd.isna(denominator):
        return np.nan
    return numerator / denominator


def _text_label(df: pd.DataFrame, primary: str, fallback: str, unknown: str) -> pd.Series:
    primary_values = df[primary] if primary in df.columns else pd.Series(index=df.index, dtype="object")
    fallback_values = df[fallback] if fallback in df.columns else pd.Series(index=df.index, dtype="object")
    primary_text = primary_values.astype("string").str.strip()
    fallback_text = fallback_values.astype("string").str.strip()
    primary_text = primary_text.mask(primary_text.eq("") | primary_text.eq("<NA>"))
    fallback_text = fallback_text.mask(fallback_text.eq("") | fallback_text.eq("<NA>"))
    return primary_text.fillna(fallback_text).fillna(unknown).astype(str)


def _merge_lookup(
    frame: pd.DataFrame,
    lookup: pd.DataFrame,
    key: str,
    columns: list[str],
    suffix: str,
) -> pd.DataFrame:
    """Merge lookup columns and coalesce into existing fields."""
    if frame.empty or lookup.empty or key not in frame.columns or key not in lookup.columns:
        return frame

    available_cols = [key] + [col for col in columns if col in lookup.columns and col != key]
    lookup_clean = lookup[available_cols].dropna(subset=[key]).drop_duplicates(subset=[key])
    if lookup_clean.empty:
        return frame

    merged = frame.merge(lookup_clean, on=key, how="left", suffixes=("", suffix))
    for col in available_cols:
        if col == key:
            continue
        lookup_col = f"{col}{suffix}"
        if lookup_col in merged.columns:
            if col in merged.columns:
                merged[col] = merged[col].combine_first(merged[lookup_col])
            else:
                merged[col] = merged[lookup_col]
            merged = merged.drop(columns=[lookup_col])
    return merged


def enrich_purchase_orders(po: pd.DataFrame, suppliers: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Add supplier/item attributes and calculated spend to PO rows."""
    po = po.copy()
    if po.empty:
        return po

    po = _merge_lookup(po, suppliers, "Supplier_ID", CANONICAL_COLUMNS["suppliers"], "_supplier")
    po = _merge_lookup(po, items, "SKU", CANONICAL_COLUMNS["items"], "_item")

    if "Unit_Price" in po.columns and "Unit_Cost" in po.columns:
        po["Unit_Price"] = po["Unit_Price"].combine_first(po["Unit_Cost"])

    po["Qty_Ordered"] = pd.to_numeric(po.get("Qty_Ordered"), errors="coerce")
    po["Unit_Price"] = pd.to_numeric(po.get("Unit_Price"), errors="coerce")
    po["Spend"] = po["Qty_Ordered"].fillna(0) * po["Unit_Price"].fillna(0)
    po["Supplier_Label"] = _text_label(po, "Supplier_Name", "Supplier_ID", "Unknown Supplier")
    po["Item_Label"] = _text_label(po, "Item_Name", "SKU", "Unknown Item")
    return po


def _aggregate_po_lookup(po: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    if po.empty or not all(key in po.columns for key in keys):
        return pd.DataFrame()

    usable = po.dropna(subset=keys)
    if usable.empty:
        return pd.DataFrame()

    agg: dict[str, Any] = {
        "PO_Date": "first",
        "Expected_Receipt_Date": "first",
        "Qty_Ordered": "sum",
        "Unit_Price": "mean",
        "Supplier_ID": "first",
        "Supplier_Name": "first",
        "Supplier_Label": "first",
        "Item_Name": "first",
        "Item_Label": "first",
        "Category": "first",
        "Country": "first",
        "Item_Category": "first",
        "PO_Status": "first",
    }
    agg = {col: func for col, func in agg.items() if col in usable.columns and col not in keys}
    return usable.groupby(keys, dropna=False).agg(agg).reset_index()


def enrich_receipts(grn: pd.DataFrame, po: pd.DataFrame, suppliers: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Add PO context and delivery metrics to GRN rows."""
    grn = grn.copy()
    if grn.empty:
        return grn

    keys = ["PO_ID", "SKU"] if "SKU" in grn.columns and "SKU" in po.columns else ["PO_ID"]
    po_lookup = _aggregate_po_lookup(po, keys)
    if not po_lookup.empty:
        grn = grn.merge(po_lookup, on=keys, how="left", suffixes=("", "_po"))
        for col in ["Supplier_ID", "Supplier_Name", "Item_Name"]:
            po_col = f"{col}_po"
            if po_col in grn.columns:
                grn[col] = grn[col].combine_first(grn[po_col]) if col in grn.columns else grn[po_col]
                grn = grn.drop(columns=[po_col])

    grn = _merge_lookup(grn, suppliers, "Supplier_ID", CANONICAL_COLUMNS["suppliers"], "_supplier")
    grn = _merge_lookup(grn, items, "SKU", CANONICAL_COLUMNS["items"], "_item")
    grn["Qty_Received"] = pd.to_numeric(grn.get("Qty_Received"), errors="coerce")
    grn["Qty_Rejected"] = pd.to_numeric(grn.get("Qty_Rejected"), errors="coerce").fillna(0)
    grn["Qty_Ordered"] = pd.to_numeric(grn.get("Qty_Ordered"), errors="coerce")

    receipt_date = grn.get("Receipt_Date")
    expected_date = grn.get("Expected_Receipt_Date")
    po_date = grn.get("PO_Date")
    valid_delivery_dates = receipt_date.notna() & expected_date.notna()
    grn["On_Time_Flag"] = np.where(valid_delivery_dates, (receipt_date <= expected_date).astype(float), np.nan)
    grn["Late_Delivery"] = valid_delivery_dates & (receipt_date > expected_date)

    valid_lead_dates = receipt_date.notna() & po_date.notna()
    grn["Lead_Time_Days"] = np.where(valid_lead_dates, (receipt_date - po_date).dt.days, np.nan)
    grn["Fill_Rate_Row"] = grn.apply(
        lambda row: _safe_divide(row.get("Qty_Received", np.nan), row.get("Qty_Ordered", np.nan)), axis=1
    )
    grn["Rejection_Rate_Row"] = grn.apply(
        lambda row: _safe_divide(row.get("Qty_Rejected", np.nan), row.get("Qty_Received", np.nan)), axis=1
    )
    grn["Supplier_Label"] = _text_label(grn, "Supplier_Name", "Supplier_ID", "Unknown Supplier")
    grn["Item_Label"] = _text_label(grn, "Item_Name", "SKU", "Unknown Item")
    return grn


def _movement_sign(movement_type: Any, qty: Any) -> float:
    text = "" if pd.isna(movement_type) else str(movement_type).strip().lower()
    numeric_qty = pd.to_numeric(qty, errors="coerce")
    if pd.isna(numeric_qty):
        return np.nan

    outbound_terms = ["out", "issue", "sale", "ship", "consume", "usage", "decrease", "dispatch"]
    inbound_terms = ["in", "receipt", "purchase", "return", "increase", "opening", "adjustment in"]
    if any(term in text for term in outbound_terms):
        return -abs(float(numeric_qty))
    if any(term in text for term in inbound_terms):
        return abs(float(numeric_qty))
    return float(numeric_qty)


def enrich_inventory_movements(inventory: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Add item attributes and signed stock movement quantity."""
    inventory = inventory.copy()
    if inventory.empty:
        return inventory

    inventory = _merge_lookup(inventory, items, "SKU", CANONICAL_COLUMNS["items"], "_item")
    inventory["Qty"] = pd.to_numeric(inventory.get("Qty"), errors="coerce")
    inventory["Unit_Cost"] = pd.to_numeric(inventory.get("Unit_Cost"), errors="coerce")
    inventory["Signed_Qty"] = inventory.apply(lambda row: _movement_sign(row.get("Movement_Type"), row.get("Qty")), axis=1)
    inventory["Item_Label"] = _text_label(inventory, "Item_Name", "SKU", "Unknown Item")
    return inventory


def build_analysis_model(datasets: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Build enriched tables used by KPIs, charts, and exception logic."""
    suppliers = datasets.get("suppliers", empty_dataset("suppliers")).copy()
    items = datasets.get("items", empty_dataset("items")).copy()

    if not suppliers.empty:
        suppliers["Supplier_Label"] = _text_label(suppliers, "Supplier_Name", "Supplier_ID", "Unknown Supplier")
    if not items.empty:
        items["Item_Label"] = _text_label(items, "Item_Name", "SKU", "Unknown Item")

    po = enrich_purchase_orders(datasets.get("po", empty_dataset("po")), suppliers, items)
    grn = enrich_receipts(datasets.get("grn", empty_dataset("grn")), po, suppliers, items)
    inventory = enrich_inventory_movements(datasets.get("inventory", empty_dataset("inventory")), items)

    return {
        "suppliers": suppliers,
        "items": items,
        "po": po,
        "grn": grn,
        "inventory": inventory,
        "kpis": datasets.get("kpis", empty_dataset("kpis")).copy(),
        "dashboard": datasets.get("dashboard", empty_dataset("dashboard")).copy(),
    }


def unique_options(*series_list: pd.Series) -> list[str]:
    """Return sorted, non-empty filter options from one or more Series."""
    values: list[str] = []
    for series in series_list:
        if series is None or series.empty:
            continue
        values.extend(
            series.dropna()
            .astype(str)
            .map(str.strip)
            .replace({"": np.nan, "nan": np.nan, "None": np.nan})
            .dropna()
            .tolist()
        )
    return sorted(set(values), key=lambda item: item.lower())


def available_date_bounds(model: dict[str, pd.DataFrame]) -> tuple[pd.Timestamp | None, pd.Timestamp | None]:
    """Find the min/max operational dates across loaded transactional tables."""
    date_values = []
    for key, date_col in [("po", "PO_Date"), ("grn", "Receipt_Date"), ("inventory", "Movement_Date")]:
        frame = model.get(key, pd.DataFrame())
        if date_col in frame.columns:
            date_values.append(frame[date_col].dropna())

    if not date_values:
        return None, None
    combined = pd.concat(date_values)
    if combined.empty:
        return None, None
    return combined.min(), combined.max()


def _filter_date_range(
    frame: pd.DataFrame, date_col: str, start_date: pd.Timestamp | None, end_date: pd.Timestamp | None
) -> pd.DataFrame:
    if frame.empty or date_col not in frame.columns or (start_date is None and end_date is None):
        return frame

    mask = pd.Series(True, index=frame.index)
    if start_date is not None:
        mask &= frame[date_col] >= start_date
    if end_date is not None:
        mask &= frame[date_col] <= end_date
    return frame.loc[mask].copy()


def _filter_in(frame: pd.DataFrame, column: str, selected: list[str]) -> pd.DataFrame:
    if frame.empty or not selected or column not in frame.columns:
        return frame
    return frame.loc[frame[column].astype(str).isin(selected)].copy()


def apply_filters(model: dict[str, pd.DataFrame], filters: dict[str, Any]) -> dict[str, pd.DataFrame]:
    """Apply sidebar filters to enriched operational tables."""
    start_date = filters.get("start_date")
    end_date = filters.get("end_date")
    result = {key: frame.copy() for key, frame in model.items()}

    result["po"] = _filter_date_range(result["po"], "PO_Date", start_date, end_date)
    result["grn"] = _filter_date_range(result["grn"], "Receipt_Date", start_date, end_date)
    result["inventory"] = _filter_date_range(result["inventory"], "Movement_Date", None, end_date)

    for key in ["po", "grn"]:
        result[key] = _filter_in(result[key], "Supplier_Label", filters.get("suppliers", []))
        result[key] = _filter_in(result[key], "Category", filters.get("supplier_categories", []))
        result[key] = _filter_in(result[key], "Country", filters.get("countries", []))
        result[key] = _filter_in(result[key], "SKU", filters.get("skus", []))
        result[key] = _filter_in(result[key], "Item_Category", filters.get("item_categories", []))

    result["po"] = _filter_in(result["po"], "PO_Status", filters.get("po_statuses", []))
    result["inventory"] = _filter_in(result["inventory"], "SKU", filters.get("skus", []))
    result["inventory"] = _filter_in(result["inventory"], "Item_Category", filters.get("item_categories", []))
    result["items"] = _filter_in(result["items"], "SKU", filters.get("skus", []))
    result["items"] = _filter_in(result["items"], "Item_Category", filters.get("item_categories", []))
    return result


def calculate_inventory_status(
    inventory: pd.DataFrame,
    items: pd.DataFrame,
    end_date: pd.Timestamp | None = None,
    lookback_days: int = 90,
) -> pd.DataFrame:
    """Calculate stock, value, days of cover, low stock, excess stock, and ABC class."""
    output_cols = [
        "SKU",
        "Item_Label",
        "Item_Category",
        "Stock_On_Hand",
        "Unit_Cost",
        "Inventory_Value",
        "Avg_Daily_Outbound",
        "Days_Cover",
        "Reorder_Point",
        "Safety_Stock",
        "Low_Stock",
        "Excess_Stock",
        "ABC_Class",
    ]
    if inventory.empty:
        return pd.DataFrame(columns=output_cols)

    movements = inventory.copy()
    if end_date is not None and "Movement_Date" in movements.columns:
        movements = movements.loc[movements["Movement_Date"].isna() | (movements["Movement_Date"] <= end_date)].copy()
    if movements.empty:
        return pd.DataFrame(columns=output_cols)

    stock = movements.groupby("SKU", dropna=False)["Signed_Qty"].sum(min_count=1).reset_index()
    stock = stock.rename(columns={"Signed_Qty": "Stock_On_Hand"})

    item_cols = [
        col
        for col in ["SKU", "Item_Name", "Item_Category", "Unit_Cost", "Reorder_Point", "Safety_Stock", "Item_Label"]
        if col in items.columns
    ]
    if "SKU" in item_cols:
        stock = stock.merge(items[item_cols].drop_duplicates("SKU"), on="SKU", how="left")

    movement_cost = (
        movements.dropna(subset=["SKU"])
        .sort_values("Movement_Date")
        .groupby("SKU")["Unit_Cost"]
        .last()
        .reset_index()
        .rename(columns={"Unit_Cost": "Movement_Unit_Cost"})
    )
    stock = stock.merge(movement_cost, on="SKU", how="left")
    stock["Unit_Cost"] = stock.get("Unit_Cost", pd.Series(index=stock.index, dtype="float")).combine_first(
        stock["Movement_Unit_Cost"]
    )
    stock = stock.drop(columns=["Movement_Unit_Cost"], errors="ignore")
    stock["Stock_On_Hand"] = pd.to_numeric(stock["Stock_On_Hand"], errors="coerce").fillna(0)
    stock["Unit_Cost"] = pd.to_numeric(stock["Unit_Cost"], errors="coerce").fillna(0)
    stock["Inventory_Value"] = stock["Stock_On_Hand"] * stock["Unit_Cost"]

    if end_date is None and "Movement_Date" in movements.columns and movements["Movement_Date"].notna().any():
        end_date = movements["Movement_Date"].max()
    if end_date is not None and "Movement_Date" in movements.columns:
        start_lookback = end_date - pd.Timedelta(days=lookback_days)
        outbound = movements.loc[
            (movements["Movement_Date"] >= start_lookback)
            & (movements["Movement_Date"] <= end_date)
            & (movements["Signed_Qty"] < 0)
        ].copy()
    else:
        outbound = movements.loc[movements["Signed_Qty"] < 0].copy()

    avg_outbound = (
        outbound.assign(Outbound_Qty=outbound["Signed_Qty"].abs())
        .groupby("SKU")["Outbound_Qty"]
        .sum()
        .div(max(lookback_days, 1))
        .reset_index()
        .rename(columns={"Outbound_Qty": "Avg_Daily_Outbound"})
    )
    stock = stock.merge(avg_outbound, on="SKU", how="left")
    stock["Avg_Daily_Outbound"] = stock["Avg_Daily_Outbound"].fillna(0)
    stock["Days_Cover"] = stock.apply(
        lambda row: _safe_divide(row["Stock_On_Hand"], row["Avg_Daily_Outbound"]), axis=1
    )

    for col in ["Reorder_Point", "Safety_Stock"]:
        if col not in stock.columns:
            stock[col] = np.nan
        stock[col] = pd.to_numeric(stock[col], errors="coerce")
    stock["Stock_Threshold"] = stock[["Reorder_Point", "Safety_Stock"]].max(axis=1, skipna=True)
    stock["Low_Stock"] = stock["Stock_Threshold"].notna() & (stock["Stock_On_Hand"] <= stock["Stock_Threshold"])
    stock["Excess_Stock"] = (stock["Days_Cover"] > 120) | (
        stock["Stock_Threshold"].notna() & (stock["Stock_On_Hand"] > stock["Stock_Threshold"] * 2.5)
    )

    total_value = stock["Inventory_Value"].sum()
    stock = stock.sort_values("Inventory_Value", ascending=False)
    if total_value > 0:
        stock["Cumulative_Value_Percent"] = stock["Inventory_Value"].cumsum() / total_value
        stock["ABC_Class"] = np.select(
            [stock["Cumulative_Value_Percent"] <= 0.80, stock["Cumulative_Value_Percent"] <= 0.95],
            ["A", "B"],
            default="C",
        )
    else:
        stock["Cumulative_Value_Percent"] = np.nan
        stock["ABC_Class"] = "Unclassified"

    stock["Item_Label"] = _text_label(stock, "Item_Name", "SKU", "Unknown Item")
    return stock


def calculate_line_fulfillment(po: pd.DataFrame, grn: pd.DataFrame) -> pd.DataFrame:
    """Calculate received quantity and partial delivery status by PO line."""
    if po.empty:
        return pd.DataFrame()

    keys = ["PO_ID", "SKU"] if "SKU" in po.columns else ["PO_ID"]
    group_cols = keys + [
        col
        for col in ["Supplier_Label", "Item_Label", "Category", "Country", "Item_Category", "Expected_Receipt_Date"]
        if col in po.columns
    ]
    ordered = (
        po.groupby(group_cols, dropna=False)
        .agg(Qty_Ordered=("Qty_Ordered", "sum"), Spend=("Spend", "sum"))
        .reset_index()
    )

    if grn.empty or not all(key in grn.columns for key in keys):
        ordered["Qty_Received"] = 0
        ordered["Qty_Rejected"] = 0
    else:
        received = (
            grn.groupby(keys, dropna=False)
            .agg(Qty_Received=("Qty_Received", "sum"), Qty_Rejected=("Qty_Rejected", "sum"))
            .reset_index()
        )
        ordered = ordered.merge(received, on=keys, how="left")
        ordered["Qty_Received"] = ordered["Qty_Received"].fillna(0)
        ordered["Qty_Rejected"] = ordered["Qty_Rejected"].fillna(0)

    ordered["Fill_Rate"] = ordered.apply(lambda row: _safe_divide(row["Qty_Received"], row["Qty_Ordered"]), axis=1)
    ordered["Rejection_Rate"] = ordered.apply(
        lambda row: _safe_divide(row["Qty_Rejected"], row["Qty_Received"]), axis=1
    )
    ordered["Partial_Delivery"] = ordered["Qty_Received"] < ordered["Qty_Ordered"]
    return ordered


def calculate_kpis(model: dict[str, pd.DataFrame], inventory_status: pd.DataFrame) -> dict[str, float]:
    """Calculate the dashboard's headline KPI values."""
    po = model.get("po", pd.DataFrame())
    grn = model.get("grn", pd.DataFrame())
    line_fill = calculate_line_fulfillment(po, grn)

    total_spend = po["Spend"].sum() if "Spend" in po.columns else 0
    po_count = po["PO_ID"].nunique() if "PO_ID" in po.columns and po["PO_ID"].notna().any() else len(po)
    active_suppliers = po["Supplier_Label"].nunique() if "Supplier_Label" in po.columns else 0
    avg_po_value = _safe_divide(total_spend, po_count)

    ordered_qty = po["Qty_Ordered"].sum() if "Qty_Ordered" in po.columns else 0
    received_qty = grn["Qty_Received"].sum() if "Qty_Received" in grn.columns else 0
    rejected_qty = grn["Qty_Rejected"].sum() if "Qty_Rejected" in grn.columns else 0
    on_time_rate = grn["On_Time_Flag"].mean() if "On_Time_Flag" in grn.columns else np.nan
    avg_lead_time = grn["Lead_Time_Days"].mean() if "Lead_Time_Days" in grn.columns else np.nan
    fill_rate = _safe_divide(line_fill["Qty_Received"].sum(), line_fill["Qty_Ordered"].sum()) if not line_fill.empty else np.nan
    rejection_rate = _safe_divide(rejected_qty, received_qty)

    stock_on_hand = inventory_status["Stock_On_Hand"].sum() if "Stock_On_Hand" in inventory_status.columns else 0
    inventory_value = inventory_status["Inventory_Value"].sum() if "Inventory_Value" in inventory_status.columns else 0
    low_stock_count = int(inventory_status["Low_Stock"].sum()) if "Low_Stock" in inventory_status.columns else 0
    avg_daily_outbound = inventory_status["Avg_Daily_Outbound"].sum() if "Avg_Daily_Outbound" in inventory_status.columns else 0
    days_cover = _safe_divide(stock_on_hand, avg_daily_outbound)
    late_delivery_count = int(grn["Late_Delivery"].sum()) if "Late_Delivery" in grn.columns else 0

    return {
        "Total Spend": total_spend,
        "Number of POs": po_count,
        "Active Suppliers": active_suppliers,
        "Average PO Value": avg_po_value,
        "On-Time Delivery Rate": on_time_rate,
        "Average Lead Time": avg_lead_time,
        "Fill Rate": fill_rate,
        "Rejection Rate": rejection_rate,
        "Total Quantity Ordered": ordered_qty,
        "Total Quantity Received": received_qty,
        "Stock On Hand": stock_on_hand,
        "Inventory Value": inventory_value,
        "Days of Cover": days_cover,
        "Low Stock Count": low_stock_count,
        "Late Delivery Count": late_delivery_count,
    }


def supplier_performance(model: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Build supplier-level performance ranking metrics."""
    po = model.get("po", pd.DataFrame())
    grn = model.get("grn", pd.DataFrame())
    line_fill = calculate_line_fulfillment(po, grn)
    if po.empty and grn.empty:
        return pd.DataFrame()

    spend = pd.DataFrame()
    if not po.empty and "Supplier_Label" in po.columns:
        spend = (
            po.groupby("Supplier_Label", dropna=False)
            .agg(
                Spend=("Spend", "sum"),
                PO_Count=("PO_ID", pd.Series.nunique),
                Qty_Ordered=("Qty_Ordered", "sum"),
                Category=("Category", "first"),
                Country=("Country", "first"),
            )
            .reset_index()
        )

    delivery = pd.DataFrame()
    if not grn.empty and "Supplier_Label" in grn.columns:
        delivery = (
            grn.groupby("Supplier_Label", dropna=False)
            .agg(
                On_Time_Rate=("On_Time_Flag", "mean"),
                Avg_Lead_Time=("Lead_Time_Days", "mean"),
                Qty_Received=("Qty_Received", "sum"),
                Qty_Rejected=("Qty_Rejected", "sum"),
            )
            .reset_index()
        )

    fill = pd.DataFrame()
    if not line_fill.empty and "Supplier_Label" in line_fill.columns:
        fill = (
            line_fill.groupby("Supplier_Label", dropna=False)
            .agg(Line_Qty_Ordered=("Qty_Ordered", "sum"), Line_Qty_Received=("Qty_Received", "sum"))
            .reset_index()
        )
        fill["Fill_Rate"] = fill.apply(
            lambda row: _safe_divide(row["Line_Qty_Received"], row["Line_Qty_Ordered"]), axis=1
        )

    frames = [frame for frame in [spend, delivery, fill] if not frame.empty]
    performance = frames[0]
    for frame in frames[1:]:
        performance = performance.merge(frame, on="Supplier_Label", how="outer")

    if "Qty_Rejected" in performance.columns and "Qty_Received" in performance.columns:
        performance["Rejection_Rate"] = performance.apply(
            lambda row: _safe_divide(row.get("Qty_Rejected", np.nan), row.get("Qty_Received", np.nan)), axis=1
        )
    else:
        performance["Rejection_Rate"] = np.nan

    performance["Risk_Flag"] = np.where(
        (performance.get("On_Time_Rate", pd.Series(index=performance.index)) < 0.85)
        | (performance.get("Fill_Rate", pd.Series(index=performance.index)) < 0.90)
        | (performance.get("Rejection_Rate", pd.Series(index=performance.index)) > 0.05),
        "Risk",
        "Monitor",
    )
    performance["Top_Performer"] = np.where(
        (performance.get("On_Time_Rate", pd.Series(index=performance.index)) >= 0.95)
        & (performance.get("Fill_Rate", pd.Series(index=performance.index)) >= 0.95)
        & (performance.get("Rejection_Rate", pd.Series(index=performance.index)).fillna(0) <= 0.02),
        "Yes",
        "No",
    )
    return performance.sort_values("Spend", ascending=False, na_position="last")


def generate_insights(kpis: dict[str, float], supplier_table: pd.DataFrame, inventory_status: pd.DataFrame) -> list[str]:
    """Generate concise plain-English business insights."""
    insights: list[str] = []
    on_time = kpis.get("On-Time Delivery Rate", np.nan)
    rejection = kpis.get("Rejection Rate", np.nan)
    low_stock = kpis.get("Low Stock Count", 0)
    late_count = kpis.get("Late Delivery Count", 0)

    if not pd.isna(on_time):
        if on_time >= 0.95:
            insights.append(f"Delivery reliability is strong at {on_time:.1%}, supporting stable replenishment.")
        elif on_time >= 0.85:
            insights.append(f"On-time delivery is {on_time:.1%}; a few supplier follow-ups could reduce schedule risk.")
        else:
            insights.append(f"On-time delivery is only {on_time:.1%}, which should be reviewed with priority suppliers.")

    if not supplier_table.empty and "Spend" in supplier_table.columns:
        top_supplier = supplier_table.sort_values("Spend", ascending=False).iloc[0]
        insights.append(f"{top_supplier['Supplier_Label']} is the largest spend supplier and deserves regular review.")
    if low_stock:
        insights.append(f"{int(low_stock)} SKU(s) are at or below planning thresholds and may need reorder action.")
    if late_count:
        insights.append(f"{late_count} late receipt(s) are visible in the selected period.")
    if not pd.isna(rejection) and rejection > 0.03:
        insights.append(f"Rejected quantity is {rejection:.1%} of received quantity, suggesting a quality follow-up.")
    if not insights:
        insights.append("No major operational exceptions are visible in the selected data slice.")
    return insights


def missing_reference_summary(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Find transactional rows with missing supplier, item, or PO references."""
    rows: list[dict[str, Any]] = []
    suppliers = datasets.get("suppliers", pd.DataFrame())
    items = datasets.get("items", pd.DataFrame())
    po = datasets.get("po", pd.DataFrame())
    grn = datasets.get("grn", pd.DataFrame())
    inventory = datasets.get("inventory", pd.DataFrame())

    supplier_ids = set(suppliers["Supplier_ID"].dropna()) if "Supplier_ID" in suppliers.columns else set()
    skus = set(items["SKU"].dropna()) if "SKU" in items.columns else set()
    po_ids = set(po["PO_ID"].dropna()) if "PO_ID" in po.columns else set()

    if supplier_ids and not po.empty and "Supplier_ID" in po.columns:
        for _, row in po.loc[po["Supplier_ID"].notna() & ~po["Supplier_ID"].isin(supplier_ids)].iterrows():
            rows.append({"Source": "PO", "Issue": "Supplier_ID not found in supplier master", "Key": row.get("Supplier_ID"), "Record": row.get("PO_ID")})
    if skus and not po.empty and "SKU" in po.columns:
        for _, row in po.loc[po["SKU"].notna() & ~po["SKU"].isin(skus)].iterrows():
            rows.append({"Source": "PO", "Issue": "SKU not found in item master", "Key": row.get("SKU"), "Record": row.get("PO_ID")})
    if po_ids and not grn.empty and "PO_ID" in grn.columns:
        for _, row in grn.loc[grn["PO_ID"].notna() & ~grn["PO_ID"].isin(po_ids)].iterrows():
            rows.append({"Source": "GRN", "Issue": "PO_ID not found in PO transactions", "Key": row.get("PO_ID"), "Record": row.get("GRN_ID")})
    if skus and not inventory.empty and "SKU" in inventory.columns:
        for _, row in inventory.loc[inventory["SKU"].notna() & ~inventory["SKU"].isin(skus)].iterrows():
            rows.append({"Source": "Inventory", "Issue": "SKU not found in item master", "Key": row.get("SKU"), "Record": row.get("Movement_ID")})
    return pd.DataFrame(rows)


def inconsistent_date_summary(model: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Find date sequences that do not make operational sense."""
    rows: list[dict[str, Any]] = []
    po = model.get("po", pd.DataFrame())
    grn = model.get("grn", pd.DataFrame())

    if not po.empty and {"PO_Date", "Expected_Receipt_Date"}.issubset(po.columns):
        bad = po.loc[po["PO_Date"].notna() & po["Expected_Receipt_Date"].notna() & (po["Expected_Receipt_Date"] < po["PO_Date"])]
        for _, row in bad.iterrows():
            rows.append({"Source": "PO", "Issue": "Expected receipt date is before PO date", "Record": row.get("PO_ID")})
    if not grn.empty and {"PO_Date", "Receipt_Date"}.issubset(grn.columns):
        bad = grn.loc[grn["PO_Date"].notna() & grn["Receipt_Date"].notna() & (grn["Receipt_Date"] < grn["PO_Date"])]
        for _, row in bad.iterrows():
            rows.append({"Source": "GRN", "Issue": "Receipt date is before PO date", "Record": row.get("GRN_ID")})
    return pd.DataFrame(rows)


def duplicate_po_rows(po: pd.DataFrame) -> pd.DataFrame:
    """Detect duplicate PO rows using PO_ID and SKU where available."""
    if po.empty:
        return pd.DataFrame()
    subset = [col for col in ["PO_ID", "SKU"] if col in po.columns]
    return po.loc[po.duplicated(subset=subset, keep=False)].copy() if subset else po.loc[po.duplicated(keep=False)].copy()


def get_exceptions(
    datasets: dict[str, pd.DataFrame],
    model: dict[str, pd.DataFrame],
    inventory_status: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    """Create exception tables for delivery, quality, stock, reference, date, and duplicate risks."""
    po = model.get("po", pd.DataFrame())
    grn = model.get("grn", pd.DataFrame())
    late = grn.loc[grn.get("Late_Delivery", pd.Series(False, index=grn.index)).fillna(False)].copy()
    line_fill = calculate_line_fulfillment(po, grn)
    partial = line_fill.loc[line_fill["Partial_Delivery"]].copy() if not line_fill.empty else pd.DataFrame()

    high_rejection = pd.DataFrame()
    if not grn.empty:
        group_cols = [col for col in ["SKU", "Item_Label", "Supplier_Label"] if col in grn.columns]
        if group_cols:
            high_rejection = (
                grn.groupby(group_cols, dropna=False)
                .agg(Qty_Received=("Qty_Received", "sum"), Qty_Rejected=("Qty_Rejected", "sum"))
                .reset_index()
            )
            high_rejection["Rejection_Rate"] = high_rejection.apply(
                lambda row: _safe_divide(row["Qty_Rejected"], row["Qty_Received"]), axis=1
            )
            high_rejection = high_rejection.loc[
                (high_rejection["Qty_Rejected"] > 0) & (high_rejection["Rejection_Rate"] >= 0.03)
            ].sort_values("Rejection_Rate", ascending=False)

    low_stock = inventory_status.loc[inventory_status["Low_Stock"]].copy() if "Low_Stock" in inventory_status.columns else pd.DataFrame()
    return {
        "late_deliveries": late,
        "partial_deliveries": partial,
        "high_rejection_items": high_rejection,
        "low_stock": low_stock,
        "missing_references": missing_reference_summary(datasets),
        "inconsistent_dates": inconsistent_date_summary(model),
        "duplicate_po_rows": duplicate_po_rows(po),
    }


def row_counts(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Return row counts by dataset."""
    return pd.DataFrame([{"Dataset": DATASET_LABELS.get(key, key), "Rows": len(frame)} for key, frame in datasets.items()])


def missing_value_summary(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Return missing value counts and percentages by dataset column."""
    rows: list[dict[str, Any]] = []
    for key, frame in datasets.items():
        if frame.empty:
            continue
        for col in frame.columns:
            missing = int(frame[col].isna().sum())
            rows.append(
                {
                    "Dataset": DATASET_LABELS.get(key, key),
                    "Column": col,
                    "Missing": missing,
                    "Missing_%": missing / len(frame) if len(frame) else np.nan,
                }
            )
    return pd.DataFrame(rows)


def duplicate_summary(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Return full-row duplicate counts and common business-key duplicate counts."""
    rows: list[dict[str, Any]] = []
    business_keys = {
        "suppliers": ["Supplier_ID"],
        "items": ["SKU"],
        "po": ["PO_ID", "SKU"],
        "grn": ["GRN_ID"],
        "inventory": ["Movement_ID"],
    }
    for key, frame in datasets.items():
        if frame.empty:
            rows.append({"Dataset": DATASET_LABELS.get(key, key), "Full_Row_Duplicates": 0, "Business_Key_Duplicates": 0})
            continue
        key_cols = [col for col in business_keys.get(key, []) if col in frame.columns]
        key_dupes = int(frame.duplicated(subset=key_cols, keep=False).sum()) if key_cols else 0
        rows.append(
            {
                "Dataset": DATASET_LABELS.get(key, key),
                "Full_Row_Duplicates": int(frame.duplicated(keep=False).sum()),
                "Business_Key_Duplicates": key_dupes,
            }
        )
    return pd.DataFrame(rows)


def date_quality_summary(datasets: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Return missing or invalid parsed dates by dataset."""
    rows: list[dict[str, Any]] = []
    for key, cols in DATE_COLUMNS.items():
        frame = datasets.get(key, pd.DataFrame())
        for col in cols:
            if col in frame.columns:
                rows.append(
                    {
                        "Dataset": DATASET_LABELS.get(key, key),
                        "Date_Field": col,
                        "Missing_or_Invalid": int(frame[col].isna().sum()),
                        "Rows": len(frame),
                    }
                )
    return pd.DataFrame(rows)


def empty_figure(title: str = "No data available") -> go.Figure:
    """Return a blank figure with a clear message."""
    fig = go.Figure()
    fig.add_annotation(text=title, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False)
    fig.update_layout(template="plotly_white", height=340, margin=dict(l=20, r=20, t=40, b=20))
    return fig


def style_figure(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply consistent Plotly styling."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=20, r=20, t=50, b=30),
        font=dict(color="#111827", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
    )
    return fig


def monthly_spend_chart(po: pd.DataFrame) -> go.Figure:
    """Create monthly spend trend chart."""
    if po.empty or "PO_Date" not in po.columns or "Spend" not in po.columns or po["PO_Date"].dropna().empty:
        return empty_figure("No PO spend data available")
    monthly = po.dropna(subset=["PO_Date"]).groupby(pd.Grouper(key="PO_Date", freq="MS"))["Spend"].sum().reset_index()
    fig = px.line(monthly, x="PO_Date", y="Spend", markers=True, title="Monthly Spend Trend", color_discrete_sequence=[COLOR_SEQUENCE[0]])
    fig.update_yaxes(title="Spend")
    fig.update_xaxes(title="")
    return style_figure(fig)


def on_time_trend_chart(grn: pd.DataFrame) -> go.Figure:
    """Create monthly on-time delivery trend chart."""
    if grn.empty or "Receipt_Date" not in grn.columns or "On_Time_Flag" not in grn.columns:
        return empty_figure("No receipt data available")
    usable = grn.dropna(subset=["Receipt_Date", "On_Time_Flag"])
    if usable.empty:
        return empty_figure("No valid delivery dates available")
    monthly = usable.groupby(pd.Grouper(key="Receipt_Date", freq="MS"))["On_Time_Flag"].mean().mul(100).reset_index(name="On_Time_%")
    fig = px.line(monthly, x="Receipt_Date", y="On_Time_%", markers=True, title="On-Time Delivery Trend", color_discrete_sequence=[COLOR_SEQUENCE[1]])
    fig.update_yaxes(title="On-time %", range=[0, 105])
    fig.update_xaxes(title="")
    return style_figure(fig)


def top_suppliers_spend_chart(po: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Create top suppliers by spend chart."""
    if po.empty or "Supplier_Label" not in po.columns or "Spend" not in po.columns:
        return empty_figure("No supplier spend data available")
    top = po.groupby("Supplier_Label")["Spend"].sum().sort_values(ascending=False).head(top_n).reset_index().sort_values("Spend")
    if top.empty:
        return empty_figure("No supplier spend data available")
    fig = px.bar(top, x="Spend", y="Supplier_Label", orientation="h", title=f"Top {top_n} Suppliers by Spend", color_discrete_sequence=[COLOR_SEQUENCE[0]])
    fig.update_xaxes(title="Spend")
    fig.update_yaxes(title="")
    return style_figure(fig)


def horizontal_bar_chart(
    frame: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    x_title: str | None = None,
    top_n: int = 12,
    color: str = COLOR_SEQUENCE[0],
    percent_axis: bool = False,
) -> go.Figure:
    """Create a reusable horizontal bar chart."""
    if frame.empty or x not in frame.columns or y not in frame.columns:
        return empty_figure("No data available")
    plot_data = frame[[x, y]].dropna(subset=[y]).copy()
    plot_data[x] = pd.to_numeric(plot_data[x], errors="coerce")
    plot_data = plot_data.dropna(subset=[x]).sort_values(x, ascending=False).head(top_n).sort_values(x)
    if plot_data.empty:
        return empty_figure("No data available")
    if percent_axis:
        plot_data[x] = plot_data[x] * 100
    fig = px.bar(plot_data, x=x, y=y, orientation="h", title=title, color_discrete_sequence=[color])
    fig.update_xaxes(title=x_title or x)
    fig.update_yaxes(title="")
    return style_figure(fig)


def inventory_value_by_category_chart(inventory_status: pd.DataFrame) -> go.Figure:
    """Create inventory value by item category chart."""
    if inventory_status.empty or "Item_Category" not in inventory_status.columns:
        return empty_figure("No inventory value data available")
    category = inventory_status.groupby("Item_Category", dropna=False)["Inventory_Value"].sum().reset_index().sort_values("Inventory_Value", ascending=False)
    if category.empty:
        return empty_figure("No inventory value data available")
    fig = px.bar(category, x="Item_Category", y="Inventory_Value", title="Inventory Value by Category", color="Item_Category", color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_xaxes(title="")
    fig.update_yaxes(title="Inventory value")
    fig.update_layout(showlegend=False)
    return style_figure(fig)


def format_currency(value: float) -> str:
    """Format a numeric value as currency."""
    if pd.isna(value):
        return "N/A"
    return f"${value:,.0f}"


def format_number(value: float, decimals: int = 0) -> str:
    """Format a numeric value."""
    if pd.isna(value):
        return "N/A"
    return f"{value:,.{decimals}f}"


def format_percent(value: float) -> str:
    """Format a decimal ratio as a percent."""
    if pd.isna(value):
        return "N/A"
    return f"{value:.1%}"


def to_csv_bytes(frame: pd.DataFrame) -> bytes:
    """Return a DataFrame as UTF-8 CSV bytes for downloads."""
    return frame.to_csv(index=False).encode("utf-8")


def format_compact_number(value: float) -> str:
    """Format large numbers for executive cards."""
    if pd.isna(value):
        return "N/A"
    abs_value = abs(value)
    if abs_value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f}B"
    if abs_value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs_value >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:,.0f}"


def format_compact_currency(value: float) -> str:
    """Format large currency values for executive cards."""
    if pd.isna(value):
        return "N/A"
    return f"${format_compact_number(value)}"


# ---------------------------------------------------------------------------
# Procurement spend summary parsing
# ---------------------------------------------------------------------------

SUMMARY_TABLE_TYPES = {
    "regional_spend": "Regional Spend",
    "item_quantity": "Item Quantity",
    "generic_summary": "Generic Summary",
}


def _is_blank(value: Any) -> bool:
    return value is None or (isinstance(value, float) and pd.isna(value)) or str(value).strip() == ""


def _trim_raw_sheet(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove empty sheet edges while preserving raw cell positions."""
    if frame.empty:
        return frame
    cleaned = frame.replace(r"^\s*$", np.nan, regex=True)
    row_mask = cleaned.notna().any(axis=1)
    col_mask = cleaned.notna().any(axis=0)
    if not row_mask.any() or not col_mask.any():
        return pd.DataFrame()
    row_positions = np.where(row_mask.to_numpy())[0]
    col_positions = np.where(col_mask.to_numpy())[0]
    cleaned = cleaned.iloc[
        row_positions.min() : row_positions.max() + 1,
        col_positions.min() : col_positions.max() + 1,
    ]
    return cleaned.reset_index(drop=True)


def _make_unique_columns(values: list[Any]) -> list[str]:
    """Create readable unique column names from a raw header row."""
    seen: dict[str, int] = {}
    columns: list[str] = []
    for index, value in enumerate(values):
        label = str(value).strip() if not _is_blank(value) else f"Column_{index + 1}"
        label = re.sub(r"\s+", " ", label)
        count = seen.get(label, 0)
        seen[label] = count + 1
        columns.append(label if count == 0 else f"{label}_{count + 1}")
    return columns


def _coerce_number_series(series: pd.Series) -> pd.Series:
    """Coerce business-formatted numeric text to numbers."""
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    text = series.astype(str).str.strip()
    text = text.str.replace(r"^\((.*)\)$", r"-\1", regex=True)
    text = text.str.replace(r"[\$,]", "", regex=True)
    text = text.replace({"": np.nan, "None": np.nan, "nan": np.nan, "NaN": np.nan})
    return pd.to_numeric(text, errors="coerce")


def _numeric_columns(frame: pd.DataFrame) -> dict[str, pd.Series]:
    """Return columns that contain at least one numeric value."""
    numeric: dict[str, pd.Series] = {}
    for col in frame.columns:
        values = _coerce_number_series(frame[col])
        if values.notna().sum() > 0:
            numeric[str(col)] = values
    return numeric


def _text_blob(*parts: Any) -> str:
    text = " ".join(str(part) for part in parts if part is not None)
    return normalize_token(text).replace("_", " ")


def _row_text(frame: pd.DataFrame, row_index: int) -> str:
    if row_index < 0 or row_index >= len(frame):
        return ""
    return " ".join(str(value) for value in frame.iloc[row_index].dropna().tolist())


def _candidate_header_score(frame: pd.DataFrame, row_index: int, sheet_name: str) -> int:
    """Score a raw row as a possible summary-table header."""
    row = frame.iloc[row_index]
    non_blank_positions = [idx for idx, value in enumerate(row.tolist()) if not _is_blank(value)]
    if len(non_blank_positions) < 2:
        return 0

    row_blob = _text_blob(_row_text(frame, row_index))
    context = _text_blob(sheet_name, _row_text(frame, row_index - 2), _row_text(frame, row_index - 1), _row_text(frame, row_index))
    row_numeric_count = int(_coerce_number_series(pd.Series(row.tolist())).notna().sum())
    if row_numeric_count > 0 and not any(term in row_blob for term in ["invoice", "spend", "amount", "value", "qty", "quantity", "sum"]):
        return 0
    if row_numeric_count > 0 and any(term in row_blob for term in ["grand total", "subtotal", "overall total"]):
        return 0

    score = 0
    if any(term in context for term in ["region", "country", "market", "row labels"]):
        score += 2
    if any(term in context for term in ["item", "sku", "product", "qty", "quantity"]):
        score += 2
    if any(term in context for term in ["invoice", "spend", "amount", "value", "total", "sum"]):
        score += 2
    if 2 <= len(non_blank_positions) <= 8:
        score += 1

    start, end = min(non_blank_positions), max(non_blank_positions)
    lookahead = frame.iloc[row_index + 1 : row_index + 8, start : end + 1]
    numeric_cells = 0
    for col in lookahead.columns:
        numeric_cells += int(_coerce_number_series(lookahead[col]).notna().sum())
    if numeric_cells > 0:
        score += 2
    return score


def _clean_extracted_table(table: pd.DataFrame) -> pd.DataFrame:
    """Clean an extracted summary table while preserving business columns."""
    cleaned = table.copy()
    cleaned = cleaned.replace(r"^\s*$", np.nan, regex=True).dropna(axis=0, how="all").dropna(axis=1, how="all")
    for col in cleaned.columns:
        if not pd.api.types.is_numeric_dtype(cleaned[col]):
            numeric = _coerce_number_series(cleaned[col])
            if numeric.notna().sum() >= max(1, int(cleaned[col].notna().sum() * 0.6)):
                cleaned[col] = numeric
            else:
                cleaned[col] = cleaned[col].map(lambda value: value.strip() if isinstance(value, str) else value)
    return cleaned.reset_index(drop=True)


def _classify_summary_table(table: pd.DataFrame, sheet_name: str, context: str) -> str:
    """Classify an extracted table by likely business meaning."""
    blob = _text_blob(sheet_name, context, " ".join(map(str, table.columns)))
    value_blob = _text_blob(" ".join(str(value) for value in table.head(20).to_numpy().ravel()))
    has_invoice = any(term in blob for term in ["invoice", "spend", "amount", "value"])
    has_quantity = any(term in blob for term in ["qty", "quantity", "volume", "units"])
    has_region = any(term in blob for term in ["region", "country", "market"])
    has_item = any(term in blob for term in ["item", "sku", "product", "material"])
    has_region_value = any(
        term in value_blob
        for term in [
            "north america",
            "south america",
            "emea",
            "apac",
            "europe",
            "asia",
            "africa",
            "australia",
            "middle east",
        ]
    )

    if (has_region or has_region_value or "row labels" in blob) and (has_invoice or "total invoice" in blob):
        return "regional_spend"
    if has_quantity and (has_item or "row labels" in blob):
        return "item_quantity"
    return "generic_summary"


def detect_scalar_summaries_from_sheet(raw_sheet: pd.DataFrame, sheet_name: str) -> list[dict[str, Any]]:
    """Extract one-value summaries, such as a hidden sheet with only Item Qty."""
    frame = _trim_raw_sheet(raw_sheet)
    if frame.empty:
        return []

    tables: list[dict[str, Any]] = []
    rows, cols = frame.shape
    for row_index in range(rows):
        row_values = frame.iloc[row_index].tolist()
        row_non_blank_positions = [idx for idx, value in enumerate(row_values) if not _is_blank(value)]
        for col_index in range(cols):
            label = frame.iat[row_index, col_index]
            if _is_blank(label):
                continue
            if len(row_non_blank_positions) > 1 and col_index != min(row_non_blank_positions):
                continue
            label_blob = _text_blob(label)
            is_qty_label = any(term in label_blob for term in ["item qty", "item quantity", "total qty", "total quantity"])
            is_invoice_label = any(term in label_blob for term in ["total invoice", "invoice total", "total spend"])
            if not is_qty_label and not is_invoice_label:
                continue

            candidates: list[Any] = []
            if len(row_non_blank_positions) > 1 and col_index + 1 < cols:
                candidates.append(frame.iat[row_index, col_index + 1])
            if len(row_non_blank_positions) == 1 and row_index + 1 < rows:
                candidates.append(frame.iat[row_index + 1, col_index])
            if len(row_non_blank_positions) == 1 and row_index + 1 < rows and col_index + 1 < cols:
                candidates.append(frame.iat[row_index + 1, col_index + 1])

            numeric_values = _coerce_number_series(pd.Series(candidates)).dropna()
            if numeric_values.empty:
                continue

            value = numeric_values.iloc[0]
            if is_qty_label:
                table = pd.DataFrame({"Item": ["All Items"], "Quantity": [value]})
                table_type = "item_quantity"
            else:
                table = pd.DataFrame({"Region": ["All Regions"], "Total_Invoice": [value]})
                table_type = "regional_spend"

            tables.append(
                {
                    "name": f"{SUMMARY_TABLE_TYPES[table_type]} - {sheet_name} scalar #{len(tables) + 1}",
                    "type": table_type,
                    "sheet": sheet_name,
                    "context": str(label),
                    "data": table,
                }
            )
    return tables


def detect_summary_tables_from_sheet(raw_sheet: pd.DataFrame, sheet_name: str) -> list[dict[str, Any]]:
    """Scan a messy worksheet and extract likely summary tables."""
    frame = _trim_raw_sheet(raw_sheet)
    if frame.empty:
        return []

    tables: list[dict[str, Any]] = []
    seen_signatures: set[tuple[Any, ...]] = set()
    for row_index in range(max(len(frame) - 1, 0)):
        if _candidate_header_score(frame, row_index, sheet_name) < 4:
            continue

        row = frame.iloc[row_index]
        positions = [idx for idx, value in enumerate(row.tolist()) if not _is_blank(value)]
        if len(positions) < 2:
            continue
        start, end = min(positions), max(positions)
        header = _make_unique_columns(frame.iloc[row_index, start : end + 1].tolist())

        data_rows: list[list[Any]] = []
        blank_streak = 0
        for next_row in range(row_index + 1, min(len(frame), row_index + 80)):
            values = frame.iloc[next_row, start : end + 1].tolist()
            if all(_is_blank(value) for value in values):
                blank_streak += 1
                if data_rows and blank_streak >= 1:
                    break
                continue
            blank_streak = 0
            data_rows.append(values)

        if not data_rows:
            continue

        table = _clean_extracted_table(pd.DataFrame(data_rows, columns=header))
        if table.empty or not _numeric_columns(table):
            continue

        context = " ".join(_row_text(frame, idx) for idx in range(max(0, row_index - 3), row_index + 1))
        signature = (sheet_name, tuple(table.columns), len(table), _classify_summary_table(table, sheet_name, context))
        if signature in seen_signatures:
            continue
        seen_signatures.add(signature)

        table_type = _classify_summary_table(table, sheet_name, context)
        tables.append(
            {
                "name": f"{SUMMARY_TABLE_TYPES[table_type]} - {sheet_name} #{len(tables) + 1}",
                "type": table_type,
                "sheet": sheet_name,
                "context": context,
                "data": table,
            }
        )
    return tables


def _table_dimension_column(table: pd.DataFrame, preferred_terms: list[str], context: str) -> str | None:
    """Find the most likely dimension column in an extracted table."""
    numeric = _numeric_columns(table)
    for col in table.columns:
        blob = _text_blob(col, context)
        if any(term in blob for term in preferred_terms):
            return col
    for col in table.columns:
        if str(col) not in numeric and table[col].notna().sum() > 0:
            return col
    return table.columns[0] if len(table.columns) else None


def _table_value_column(table: pd.DataFrame, preferred_terms: list[str]) -> str | None:
    """Find the most likely numeric value column in an extracted table."""
    numeric = _numeric_columns(table)
    if not numeric:
        return None
    for col in table.columns:
        blob = _text_blob(col)
        if str(col) in numeric and any(term in blob for term in preferred_terms):
            return col
    return max(numeric, key=lambda col: numeric[col].abs().sum(skipna=True))


def _drop_total_rows(frame: pd.DataFrame, label_col: str) -> pd.DataFrame:
    label = frame[label_col].astype(str).str.strip().str.lower()
    total_mask = label.str.contains(r"grand total|overall total|subtotal", regex=True, na=False) | label.eq("total")
    return frame.loc[~total_mask].copy()


def extract_regional_spend(tables: list[dict[str, Any]]) -> pd.DataFrame:
    """Extract a normalized Total Invoice by Region table from detected summaries."""
    frames: list[pd.DataFrame] = []
    for table_meta in tables:
        if table_meta["type"] != "regional_spend":
            continue
        table = table_meta["data"]
        region_col = _table_dimension_column(table, ["region", "country", "market", "row labels"], table_meta.get("context", ""))
        value_col = _table_value_column(table, ["invoice", "spend", "amount", "value", "total", "sum"])
        if region_col is None or value_col is None:
            continue
        cleaned = pd.DataFrame(
            {
                "Region": table[region_col].astype(str).str.strip(),
                "Total_Invoice": _coerce_number_series(table[value_col]),
                "Source_Sheet": table_meta["sheet"],
                "Source_Table": table_meta["name"],
            }
        )
        cleaned = cleaned.replace({"Region": {"": np.nan, "nan": np.nan, "None": np.nan}}).dropna(subset=["Region", "Total_Invoice"])
        cleaned = _drop_total_rows(cleaned, "Region")
        frames.append(cleaned)

    if not frames:
        return pd.DataFrame(columns=["Region", "Total_Invoice", "Share_of_Total", "Source_Sheet", "Source_Table"])

    combined = pd.concat(frames, ignore_index=True)
    combined = combined.groupby("Region", dropna=False, as_index=False).agg(
        Total_Invoice=("Total_Invoice", "sum"),
        Source_Sheet=("Source_Sheet", "first"),
        Source_Table=("Source_Table", "first"),
    )
    total = combined["Total_Invoice"].sum()
    combined["Share_of_Total"] = combined["Total_Invoice"] / total if total else np.nan
    return combined.sort_values("Total_Invoice", ascending=False)


def extract_item_quantity(tables: list[dict[str, Any]]) -> pd.DataFrame:
    """Extract a normalized item quantity summary from detected tables."""
    frames: list[pd.DataFrame] = []
    for table_meta in tables:
        if table_meta["type"] != "item_quantity":
            continue
        table = table_meta["data"]
        item_col = _table_dimension_column(table, ["item", "sku", "product", "material", "row labels"], table_meta.get("context", ""))
        qty_col = _table_value_column(table, ["qty", "quantity", "volume", "units", "sum"])
        if item_col is None or qty_col is None:
            continue
        cleaned = pd.DataFrame(
            {
                "Item": table[item_col].astype(str).str.strip(),
                "Quantity": _coerce_number_series(table[qty_col]),
                "Source_Sheet": table_meta["sheet"],
                "Source_Table": table_meta["name"],
            }
        )
        cleaned = cleaned.replace({"Item": {"": np.nan, "nan": np.nan, "None": np.nan}}).dropna(subset=["Item", "Quantity"])
        cleaned = _drop_total_rows(cleaned, "Item")
        frames.append(cleaned)

    if not frames:
        return pd.DataFrame(columns=["Item", "Quantity", "Share_of_Total", "Source_Sheet", "Source_Table"])

    combined = pd.concat(frames, ignore_index=True)
    combined = combined.groupby("Item", dropna=False, as_index=False).agg(
        Quantity=("Quantity", "sum"),
        Source_Sheet=("Source_Sheet", "first"),
        Source_Table=("Source_Table", "first"),
    )
    total = combined["Quantity"].sum()
    combined["Share_of_Total"] = combined["Quantity"] / total if total else np.nan
    return combined.sort_values("Quantity", ascending=False)


def _bundle_from_raw_sheets(
    source_name: str,
    raw_sheets: dict[str, pd.DataFrame],
    sheet_states: dict[str, str] | None = None,
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Build the summary dashboard bundle from raw worksheet frames."""
    sheet_states = sheet_states or {}
    messages: list[dict[str, str]] = []
    tables: list[dict[str, Any]] = []
    sheet_rows: list[dict[str, Any]] = []

    for sheet_name, raw in raw_sheets.items():
        trimmed = _trim_raw_sheet(raw)
        state = sheet_states.get(sheet_name, "visible")
        sheet_rows.append(
            {
                "Sheet": sheet_name,
                "Visibility": state,
                "Rows": int(len(trimmed)),
                "Columns": int(len(trimmed.columns)),
                "Non_Empty_Cells": int(trimmed.notna().sum().sum()) if not trimmed.empty else 0,
            }
        )
        sheet_tables = detect_summary_tables_from_sheet(trimmed, sheet_name)
        sheet_tables.extend(detect_scalar_summaries_from_sheet(trimmed, sheet_name))
        tables.extend(sheet_tables)

    regional_spend = extract_regional_spend(tables)
    item_quantity = extract_item_quantity(tables)
    if not tables:
        messages.append(
            message(
                "warning",
                "No clear summary tables were detected. The workbook may store key data in pivots, charts, or an embedded data model.",
            )
        )
    elif regional_spend.empty and item_quantity.empty:
        messages.append(
            message(
                "warning",
                "Summary tables were detected, but no region invoice or item quantity table could be confidently extracted.",
            )
        )

    if any(state != "visible" for state in sheet_states.values()):
        messages.append(message("info", "Hidden workbook sheets were detected and inspected where Python could access them."))

    bundle = {
        "source_name": source_name,
        "sheets": pd.DataFrame(sheet_rows),
        "raw_sheets": raw_sheets,
        "tables": tables,
        "regional_spend": regional_spend,
        "item_quantity": item_quantity,
    }
    return bundle, messages


def load_procurement_spend_workbook(source: Any, source_name: str = "Workbook") -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Load a semi-structured procurement workbook and extract summary-level tables."""
    from openpyxl import load_workbook

    if hasattr(source, "seek"):
        source.seek(0)
    workbook = load_workbook(filename=source, read_only=True, data_only=True)

    raw_sheets: dict[str, pd.DataFrame] = {}
    sheet_states: dict[str, str] = {}
    for worksheet in workbook.worksheets:
        rows = list(worksheet.iter_rows(values_only=True))
        raw_sheets[worksheet.title] = pd.DataFrame(rows)
        sheet_states[worksheet.title] = worksheet.sheet_state

    bundle, messages = _bundle_from_raw_sheets(source_name, raw_sheets, sheet_states)
    messages.insert(0, message("info", f"Detected {len(raw_sheets)} sheet(s) in {source_name}."))
    messages.append(
        message(
            "info",
            "This parser is designed for summary-level sample workbooks and does not require raw PO, GRN, supplier, or inventory tables.",
        )
    )
    return bundle, messages


def load_procurement_spend_csv(source: Any, source_name: str = "Uploaded CSV") -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Load a CSV as a single semi-structured summary sheet."""
    try:
        raw = pd.read_csv(source, header=None)
    except UnicodeDecodeError:
        if hasattr(source, "seek"):
            source.seek(0)
        raw = pd.read_csv(source, header=None, encoding="latin1")
    bundle, messages = _bundle_from_raw_sheets(source_name, {source_name: raw}, {source_name: "visible"})
    messages.insert(0, message("info", f"Loaded {source_name} as a summary-style CSV sheet."))
    return bundle, messages


def empty_procurement_spend_bundle(source_name: str = "No workbook loaded") -> dict[str, Any]:
    """Create an empty, non-fabricated bundle for missing or unsupported sources."""
    return {
        "source_name": source_name,
        "sheets": pd.DataFrame(columns=["Sheet", "Visibility", "Rows", "Columns", "Non_Empty_Cells"]),
        "raw_sheets": {},
        "tables": [],
        "regional_spend": pd.DataFrame(columns=["Region", "Total_Invoice", "Share_of_Total", "Source_Sheet", "Source_Table"]),
        "item_quantity": pd.DataFrame(columns=["Item", "Quantity", "Share_of_Total", "Source_Sheet", "Source_Table"]),
    }


def sample_procurement_spend_bundle() -> tuple[dict[str, Any], list[dict[str, str]]]:
    """Return an empty fallback without inventing procurement data."""
    return empty_procurement_spend_bundle("No workbook loaded"), [
        message("warning", "No workbook data is available. Upload a workbook or add the default source file to the project folder.")
    ]


def combine_procurement_spend_bundles(bundles: list[dict[str, Any]], source_name: str) -> dict[str, Any]:
    """Combine multiple uploaded CSV summary bundles."""
    if not bundles:
        return empty_procurement_spend_bundle(source_name)

    raw_sheets: dict[str, pd.DataFrame] = {}
    tables: list[dict[str, Any]] = []
    sheets = []
    regional = []
    quantity = []
    for bundle in bundles:
        raw_sheets.update(bundle.get("raw_sheets", {}))
        tables.extend(bundle.get("tables", []))
        if not bundle.get("sheets", pd.DataFrame()).empty:
            sheets.append(bundle["sheets"])
        if not bundle.get("regional_spend", pd.DataFrame()).empty:
            regional.append(bundle["regional_spend"])
        if not bundle.get("item_quantity", pd.DataFrame()).empty:
            quantity.append(bundle["item_quantity"])

    regional_spend = pd.concat(regional, ignore_index=True) if regional else pd.DataFrame(columns=["Region", "Total_Invoice", "Share_of_Total"])
    if not regional_spend.empty:
        regional_spend = regional_spend.groupby("Region", as_index=False).agg(Total_Invoice=("Total_Invoice", "sum"))
        regional_spend["Share_of_Total"] = regional_spend["Total_Invoice"] / regional_spend["Total_Invoice"].sum()

    item_quantity = pd.concat(quantity, ignore_index=True) if quantity else pd.DataFrame(columns=["Item", "Quantity", "Share_of_Total"])
    if not item_quantity.empty:
        item_quantity = item_quantity.groupby("Item", as_index=False).agg(Quantity=("Quantity", "sum"))
        item_quantity["Share_of_Total"] = item_quantity["Quantity"] / item_quantity["Quantity"].sum()

    return {
        "source_name": source_name,
        "sheets": pd.concat(sheets, ignore_index=True) if sheets else pd.DataFrame(),
        "raw_sheets": raw_sheets,
        "tables": tables,
        "regional_spend": regional_spend,
        "item_quantity": item_quantity,
    }


def procurement_spend_kpis(bundle: dict[str, Any]) -> dict[str, float]:
    """Calculate executive KPIs from extracted summary tables."""
    regional = bundle.get("regional_spend", pd.DataFrame())
    item_quantity = bundle.get("item_quantity", pd.DataFrame())
    tables = bundle.get("tables", [])

    total_invoice = regional["Total_Invoice"].sum() if not regional.empty and "Total_Invoice" in regional.columns else np.nan
    total_qty = item_quantity["Quantity"].sum() if not item_quantity.empty and "Quantity" in item_quantity.columns else np.nan
    return {
        "Total Invoice": total_invoice,
        "Total Item Quantity": total_qty,
        "Detected Summary Tables": len(tables),
        "Detected Regions": regional["Region"].nunique() if not regional.empty and "Region" in regional.columns else 0,
    }


def procurement_spend_insights(bundle: dict[str, Any], kpis: dict[str, float]) -> list[str]:
    """Generate short executive insights for summary-level procurement data."""
    regional = bundle.get("regional_spend", pd.DataFrame())
    item_quantity = bundle.get("item_quantity", pd.DataFrame())
    insights: list[str] = []

    if not regional.empty:
        top = regional.sort_values("Total_Invoice", ascending=False).iloc[0]
        insights.append(f"{top['Region']} is the largest detected spend region at {top['Share_of_Total']:.1%} of invoice value.")
    if not item_quantity.empty:
        top_item = item_quantity.sort_values("Quantity", ascending=False).iloc[0]
        insights.append(f"{top_item['Item']} has the highest detected volume at {top_item['Quantity']:,.0f} units.")
    if not pd.isna(kpis.get("Total Invoice", np.nan)) and not pd.isna(kpis.get("Total Item Quantity", np.nan)) and kpis["Total Item Quantity"]:
        insights.append(f"Average invoice value per detected unit is approximately {format_currency(kpis['Total Invoice'] / kpis['Total Item Quantity'])}.")
    if not insights:
        insights.append("Only limited summary data was detected, so the dashboard is emphasizing data availability and extraction quality.")
    return insights[:3]


def regional_spend_bar_chart(regional_spend: pd.DataFrame) -> go.Figure:
    """Create a bar chart for Total Invoice by Region."""
    if regional_spend.empty:
        return empty_figure("No regional invoice summary detected")
    data = regional_spend.sort_values("Total_Invoice", ascending=True)
    fig = px.bar(
        data,
        x="Total_Invoice",
        y="Region",
        orientation="h",
        title="Total Invoice by Region",
        color_discrete_sequence=[COLOR_SEQUENCE[0]],
    )
    fig.update_xaxes(title="Total invoice")
    fig.update_yaxes(title="")
    return style_figure(fig)


def regional_spend_share_chart(regional_spend: pd.DataFrame) -> go.Figure:
    """Create a clean share-of-spend chart by region."""
    if regional_spend.empty:
        return empty_figure("No regional share data detected")
    fig = px.pie(
        regional_spend,
        names="Region",
        values="Total_Invoice",
        hole=0.45,
        title="Share of Total Invoice",
        color_discrete_sequence=COLOR_SEQUENCE,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return style_figure(fig)


def item_quantity_chart(item_quantity: pd.DataFrame) -> go.Figure:
    """Create an item quantity summary chart."""
    if item_quantity.empty:
        return empty_figure("No item quantity summary detected")
    data = item_quantity.sort_values("Quantity", ascending=False).head(15).sort_values("Quantity")
    fig = px.bar(
        data,
        x="Quantity",
        y="Item",
        orientation="h",
        title="Item Quantity Summary",
        color_discrete_sequence=[COLOR_SEQUENCE[1]],
    )
    fig.update_xaxes(title="Quantity")
    fig.update_yaxes(title="")
    return style_figure(fig)


def workbook_metadata_summary(bundle: dict[str, Any]) -> dict[str, Any]:
    """Summarize workbook anatomy for an executive-friendly status card."""
    sheets = bundle.get("sheets", pd.DataFrame())
    tables = bundle.get("tables", [])
    hidden_count = 0
    visible_count = 0
    total_sheets = 0
    if not sheets.empty and "Visibility" in sheets.columns:
        total_sheets = len(sheets)
        hidden_count = int((sheets["Visibility"].astype(str).str.lower() != "visible").sum())
        visible_count = total_sheets - hidden_count

    table_types = [SUMMARY_TABLE_TYPES.get(table.get("type"), table.get("type")) for table in tables]
    return {
        "source_name": bundle.get("source_name", "Workbook"),
        "sheet_count": total_sheets,
        "visible_sheet_count": visible_count,
        "hidden_sheet_count": hidden_count,
        "summary_table_count": len(tables),
        "table_types": sorted(set(table_types)),
        "workbook_type": "Summary workbook",
        "coverage_status": "Summary-level only" if len(tables) else "No summary extracted",
    }


def data_coverage_status(bundle: dict[str, Any]) -> str:
    """Return a concise data coverage status label."""
    regional = bundle.get("regional_spend", pd.DataFrame())
    item_quantity = bundle.get("item_quantity", pd.DataFrame())
    if regional.empty and item_quantity.empty:
        return "No usable summary"
    if len(regional) <= 1 and len(item_quantity) <= 1:
        return "Aggregate summary only"
    return "Summary-level coverage"


def executive_narrative(bundle: dict[str, Any], kpis: dict[str, float]) -> str:
    """Generate a polished executive summary from the extracted workbook data."""
    regional = bundle.get("regional_spend", pd.DataFrame())
    item_quantity = bundle.get("item_quantity", pd.DataFrame())

    if regional.empty and item_quantity.empty:
        return (
            "No usable procurement summary was found in the accessible workbook cells. "
            "The briefing is ready to populate once a summary workbook is uploaded or added to the project folder."
        )

    known_parts: list[str] = []
    if not regional.empty:
        top_region = regional.sort_values("Total_Invoice", ascending=False).iloc[0]
        known_parts.append(
            f"visible invoice value is concentrated in {top_region['Region']} ({format_percent(top_region['Share_of_Total'])} of detected spend)"
        )
    if not item_quantity.empty:
        known_parts.append("item quantity is available as an aggregate total")

    known_text = "; ".join(known_parts)
    return (
        f"The workbook is best read as a summary briefing source: {known_text}. "
        "It does not expose supplier-, PO-, invoice-line-, or trend-level detail in the visible workbook cells, so the app keeps the analysis at executive summary level."
    )


def briefing_insight_cards(bundle: dict[str, Any], kpis: dict[str, float]) -> list[dict[str, str]]:
    """Create concise insight cards without inventing unavailable detail."""
    metadata = workbook_metadata_summary(bundle)
    regional = bundle.get("regional_spend", pd.DataFrame())
    item_quantity = bundle.get("item_quantity", pd.DataFrame())
    cards: list[dict[str, str]] = []

    if not regional.empty:
        top = regional.sort_values("Total_Invoice", ascending=False).iloc[0]
        cards.append(
            {
                "label": "Concentration",
                "headline": f"{top['Region']} dominates detected invoice value",
                "body": f"The accessible summary concentrates {format_percent(top['Share_of_Total'])} of visible invoice value in one detected region.",
            }
        )

    if not item_quantity.empty:
        cards.append(
            {
                "label": "Volume",
                "headline": "Quantity is available only as an aggregate",
                "body": f"The workbook exposes {format_number(kpis.get('Total Item Quantity', np.nan))} total item quantity, without item-level split.",
            }
        )

    if metadata["hidden_sheet_count"]:
        cards.append(
            {
                "label": "Structure",
                "headline": "Hidden-sheet summaries were recovered",
                "body": f"{metadata['hidden_sheet_count']} hidden sheet(s) were inspected and used where summary cells were accessible.",
            }
        )

    cards.append(
        {
            "label": "Best Use",
            "headline": "Briefing-ready, not transaction-ready",
            "body": "This source is best suited for executive reporting, not supplier-, invoice-, or PO-level analysis.",
        }
    )
    return cards[:4]


def spotlight_card_html(title: str, value: str, caption: str, badge: str = "", tone: str = "green") -> str:
    """Return a polished HTML spotlight card for low-cardinality summaries."""
    tones = {
        "green": ("#0f766e", "#ecfdf5", "#ccfbf1"),
        "amber": ("#b45309", "#fffbeb", "#fde68a"),
        "slate": ("#475569", "#f8fafc", "#e2e8f0"),
        "red": ("#b91c1c", "#fef2f2", "#fecaca"),
    }
    accent, background, border = tones.get(tone, tones["green"])
    badge_html = f'<span class="briefing-badge" style="border-color:{border}; color:{accent}; background:#ffffff;">{badge}</span>' if badge else ""
    return f"""
    <div class="spotlight-card" style="background:{background}; border-color:{border};">
        <div class="spotlight-topline">{title}{badge_html}</div>
        <div class="spotlight-value" style="color:{accent};">{value}</div>
        <div class="spotlight-caption">{caption}</div>
    </div>
    """


def compact_region_figure(regional_spend: pd.DataFrame) -> go.Figure:
    """Render a compact region figure that works for one or many regions."""
    if regional_spend.empty:
        return empty_figure("No regional invoice summary detected")
    data = regional_spend.sort_values("Total_Invoice", ascending=True)
    height = 128 if len(data) == 1 else min(320, 110 + len(data) * 38)
    fig = px.bar(
        data,
        x="Share_of_Total",
        y="Region",
        orientation="h",
        text=data["Share_of_Total"].map(lambda value: format_percent(value)),
        color_discrete_sequence=[COLOR_SEQUENCE[0]],
        title="Spend Contribution",
    )
    fig.update_traces(textposition="inside", cliponaxis=False, marker_line_width=0)
    fig.update_xaxes(title="", tickformat=".0%", range=[0, 1.05], showgrid=False)
    fig.update_yaxes(title="")
    return style_figure(fig, height=height)


def compact_item_quantity_figure(item_quantity: pd.DataFrame) -> go.Figure:
    """Render a compact quantity figure that avoids giant single-bar charts."""
    if item_quantity.empty:
        return empty_figure("No item quantity summary detected")
    data = item_quantity.sort_values("Quantity", ascending=True).tail(8)
    height = 128 if len(data) == 1 else min(320, 110 + len(data) * 38)
    fig = px.bar(
        data,
        x="Quantity",
        y="Item",
        orientation="h",
        text=data["Quantity"].map(lambda value: format_compact_number(value)),
        color_discrete_sequence=[COLOR_SEQUENCE[1]],
        title="Quantity Summary",
    )
    fig.update_traces(textposition="inside", cliponaxis=False, marker_line_width=0)
    fig.update_xaxes(title="", showgrid=False)
    fig.update_yaxes(title="")
    return style_figure(fig, height=height)
