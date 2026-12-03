"""
BusinessPulse 360: Module 7 - Guided Data Ingestion & Quality Suite
8-Step Interactive Pipeline for CSV and Excel business uploads:
preview, audit, schema mapping, sanitization, and session/database ingestion.
"""

from pathlib import Path
import streamlit as st
import pandas as pd
from src.utils.session import init_session_state, render_sidebar_filters, set_uploaded_data
from src.data_processing.validator import DataValidator
from src.data_processing.cleaner import DataCleaner
from src.data_processing.schema_mapper import SchemaMapper, TEMPLATE_SCHEMAS
from src.utils.visualizer import render_kpi_card, render_module_header, clean_html
from src.utils.formatting import format_number, format_percent

st.set_page_config(page_title="Data Upload & Quality | BusinessPulse 360", page_icon="📤", layout="wide")

init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 1. Unified Enterprise Module Header
st.markdown(
    render_module_header(
        "📤 Guided Data Ingestion & Quality Suite",
        "8-step guided ingestion workflow for SMB business datasets (CSV / Excel) with automated data profiling, anomaly detection, and schema validation.",
        "Data Ingestion"
    ),
    unsafe_allow_html=True
)

# Template Downloads Header
with st.expander("📥 Download Standard Dataset Templates (CSV / Excel)", expanded=False):
    st.markdown("Download pre-configured business templates to ensure seamless ingestion:")
    tpl_dir = Path(__file__).resolve().parent.parent / "data" / "templates"

    tcol1, tcol2, tcol3, tcol4 = st.columns(4)
    templates = [
        ("sales_transactions_template.csv", "Sales Transactions (Consolidated)", tcol1),
        ("orders_template.csv", "Orders Master", tcol2),
        ("customers_template.csv", "Customers Master", tcol3),
        ("products_template.csv", "Products Catalog", tcol4)
    ]
    for fname, desc, col in templates:
        fpath = tpl_dir / fname
        if fpath.exists():
            with open(fpath, "rb") as f:
                bytes_data = f.read()
            with col:
                st.download_button(
                    label=f"⬇️ {desc}",
                    data=bytes_data,
                    file_name=fname,
                    mime="text/csv",
                    use_container_width=True
                )

st.markdown("---")

# STEP 1: Upload File
st.markdown("### 📥 Step 1: Upload File (CSV or Excel)")
uploaded_file = st.file_uploader(
    "Choose a business transaction CSV or Excel file (up to 50MB):",
    type=["csv", "xlsx", "xls"]
)

if uploaded_file is None:
    st.info("👋 Upload a CSV or Excel business dataset above to begin the 8-step data validation, cleaning, and ingestion workflow.")
    st.stop()

# Load raw DataFrame safely
try:
    if uploaded_file.name.endswith(".csv"):
        raw_df = pd.read_csv(uploaded_file)
    else:
        raw_df = pd.read_excel(uploaded_file)
    st.success(f"Successfully read `{uploaded_file.name}` ({len(raw_df):,} rows, {len(raw_df.columns)} columns).")
except Exception as exc:
    st.error(f"❌ Error reading file: {str(exc)}")
    st.stop()

# Check for completely empty dataset
if raw_df.empty:
    st.error("❌ The uploaded file is completely empty (0 rows). Please upload a file containing transaction records.")
    st.stop()

# STEP 2: Instant Data Preview
st.markdown("---")
st.markdown("### 👁️ Step 2: Instant Data Preview")
st.dataframe(raw_df.head(8), use_container_width=True)

# STEP 3: Identify Column Names & Inferred Data Types
st.markdown("---")
st.markdown("### 🔍 Step 3: Column Profiles & Inferred Types")
col_summary = []
for c in raw_df.columns:
    nulls = int(raw_df[c].isna().sum())
    col_summary.append({
        "Column Name": c,
        "Inferred Dtype": str(raw_df[c].dtype),
        "Null Count": nulls,
        "Null (%)": f"{(nulls / len(raw_df)) * 100:.1f}%",
        "Unique Values": int(raw_df[c].nunique(dropna=True))
    })
st.dataframe(pd.DataFrame(col_summary), use_container_width=True)

# STEP 4: Automated Data Quality Audit
st.markdown("---")
st.markdown("### 🛡️ Step 4: Data Quality & Anomaly Audit")
validator = DataValidator()
audit_report = validator.audit(raw_df)

q1, q2, q3, q4 = st.columns(4)
with q1:
    st.markdown(
        render_kpi_card(
            "Quality Score",
            f"{audit_report.quality_score:.1f} / 100",
            delta=f"{audit_report.quality_score:.1f}%",
            delta_is_positive=(audit_report.quality_score >= 80.0),
            tooltip="Calculated composite data hygiene score"
        ),
        unsafe_allow_html=True
    )
with q2:
    st.markdown(render_kpi_card("Duplicate Rows", format_number(audit_report.duplicate_rows), tooltip="Completely identical record copies"), unsafe_allow_html=True)
with q3:
    st.markdown(render_kpi_card("Missing Cells", format_number(audit_report.missing_value_cells), tooltip="Total empty or NaN values"), unsafe_allow_html=True)
with q4:
    critical_cnt = sum(1 for iss in audit_report.issues if iss.severity == "CRITICAL")
    st.markdown(
        render_kpi_card(
            "Critical Issues",
            str(critical_cnt),
            delta="Blocked" if critical_cnt > 0 else "Ready",
            delta_is_positive=(critical_cnt == 0),
            tooltip="Blocking data hygiene violations"
        ),
        unsafe_allow_html=True
    )

if audit_report.issues:
    st.markdown("##### Detected Quality Issues:")
    for iss in audit_report.issues:
        sev_icon = "🔴" if iss.severity == "CRITICAL" else "🟡"
        st.write(f"{sev_icon} **[{iss.severity}] {iss.column}** ({iss.issue_type}): {iss.description}")
else:
    st.success("✅ Zero data quality anomalies detected! The dataset is in pristine condition.")

# STEP 5: Schema Mapping
st.markdown("---")
st.markdown("### 🗺️ Step 5: Map Columns to Standard Business Schema")

detected_template = SchemaMapper.infer_template(raw_df.columns.tolist())
selected_template = st.selectbox(
    "Select Target Business Template:",
    options=list(TEMPLATE_SCHEMAS.keys()),
    index=list(TEMPLATE_SCHEMAS.keys()).index(detected_template),
    format_func=lambda k: TEMPLATE_SCHEMAS[k]["name"]
)

schema_info = TEMPLATE_SCHEMAS[selected_template]
st.caption(f"Template Purpose: {schema_info['description']}")

suggested_mappings = SchemaMapper.suggest_mappings(selected_template, raw_df.columns.tolist())

st.markdown("##### Verify Field Mappings:")
user_mappings = {}
raw_col_options = ["(Unmapped / None)"] + raw_df.columns.tolist()

all_target_fields = schema_info["required_fields"] + schema_info["optional_fields"]
map_cols = st.columns(min(len(all_target_fields), 3))

for idx, target_field in enumerate(all_target_fields):
    col_idx = idx % 3
    is_required = target_field in schema_info["required_fields"]
    label = f"{target_field} {'*(Required)*' if is_required else ''}"
    
    suggested = suggested_mappings.get(target_field)
    default_index = raw_col_options.index(suggested) if suggested in raw_col_options else 0
    
    with map_cols[col_idx]:
        choice = st.selectbox(label, raw_col_options, index=default_index, key=f"map_{target_field}")
        if choice != "(Unmapped / None)":
            user_mappings[target_field] = choice

# Check if required fields are mapped
missing_required = [f for f in schema_info["required_fields"] if f not in user_mappings]
if missing_required:
    st.warning(f"⚠️ Required field(s) not yet mapped: **{', '.join(missing_required)}**. Please map them above before proceeding to ingestion.")

# STEP 6: Cleaning Suggestions & Options
st.markdown("---")
st.markdown("### 🧹 Step 6: Automated Cleaning Configuration")
clean_col1, clean_col2, clean_col3 = st.columns(3)
with clean_col1:
    opt_dedup = st.checkbox("Remove Identical Duplicate Rows", value=True)
with clean_col2:
    opt_impute = st.checkbox("Impute Missing Text as 'Unknown'", value=True)
with clean_col3:
    opt_dates = st.checkbox("Standardize Timestamps & Dates to ISO-8601", value=True)

# STEP 7 & 8: Confirm & Ingest
st.markdown("---")
st.markdown("### 🚀 Step 7 & 8: Confirm & Ingest into Active Analytics Engine")

if st.button("🚀 Process, Clean & Load Dataset into BusinessPulse 360", type="primary", use_container_width=True):
    if missing_required:
        st.error(f"❌ Cannot Ingest: Required field(s) **{', '.join(missing_required)}** are not mapped. Please select the corresponding columns in Step 5.")
    else:
        with st.spinner("Applying automated sanitization and updating analytical session..."):
            # Apply cleaner
            cleaner = DataCleaner()
            cleaned_df, clean_report = cleaner.clean(
                raw_df,
                drop_duplicates=opt_dedup,
                impute_categoricals=opt_impute,
                standardize_dates=opt_dates
            )

            # Apply mapped columns
            reverse_map = {v: k for k, v in user_mappings.items()}
            mapped_df = cleaned_df.rename(columns=reverse_map)

            # Standardize essentials for analytical engine
            if "order_date" in mapped_df.columns and "order_purchase_timestamp" not in mapped_df.columns:
                mapped_df["order_purchase_timestamp"] = mapped_df["order_date"]
            if "order_id" not in mapped_df.columns:
                mapped_df["order_id"] = [f"ORD_{i:05d}" for i in range(1, len(mapped_df) + 1)]
            if "order_status" not in mapped_df.columns:
                mapped_df["order_status"] = mapped_df.get("status", "delivered")
            if "total_price" not in mapped_df.columns:
                mapped_df["total_price"] = mapped_df.get("price", mapped_df.get("order_value", 0.0))

            # Ensure total_price is positive numeric
            mapped_df["total_price"] = pd.to_numeric(mapped_df["total_price"], errors="coerce").fillna(0.0)
            mapped_df["total_price"] = mapped_df["total_price"].apply(lambda v: max(0.0, v))

            # Ingest into session
            set_uploaded_data(mapped_df, uploaded_file.name)

            st.success(f"🎉 Ingestion Complete! Cleaned dataset with {len(mapped_df):,} records is now active across all dashboard pages.")
            
            with st.expander("View Ingestion Audit Log", expanded=True):
                st.write(f"- Initial Rows: **{clean_report.initial_rows:,}**")
                st.write(f"- Final Usable Rows: **{clean_report.final_rows:,}**")
                st.write(f"- Duplicates Eliminated: **{clean_report.duplicates_removed:,}**")
                st.write(f"- Categorical Imputations: **{clean_report.nulls_imputed:,}**")
                st.markdown("##### Transformations Applied:")
                for mod in clean_report.modifications:
                    st.write(f"• {mod}")
