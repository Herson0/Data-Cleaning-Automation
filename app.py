import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(page_title="CleanFlow | Data Cleaning", page_icon="🧹", layout="wide")

st.markdown("""
<style>
    .main {background-color: #f7f9fc;}
    .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    .hero {padding: 22px; border-radius: 16px; background: linear-gradient(110deg,#163a70,#3978c6); color: white; margin-bottom: 18px;}
    .hero h1 {color: white; margin: 0;}
    .hero p {color: #e8f1ff; margin: 6px 0 0 0;}
    div[data-testid="stMetric"] {background: white; padding: 14px; border-radius: 12px; border: 1px solid #e8edf5;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🧹 CleanFlow</h1>
    <p>Upload, clean, analyse and export your data — all in one place.</p>
</div>
""", unsafe_allow_html=True)

st.sidebar.header("Upload your dataset")
uploaded_file = st.sidebar.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx", "xls"])

if uploaded_file is None:
    st.info("Upload a CSV or Excel file from the sidebar to get started.")
    st.subheader("What CleanFlow can do")
    c1, c2, c3 = st.columns(3)
    c1.metric("01", "Find missing values")
    c2.metric("02", "Remove duplicates")
    c3.metric("03", "Create reports")
    st.markdown("You can also try the included `sample_data.csv` file.")
    st.stop()

try:
    if uploaded_file.name.lower().endswith(".csv"):
        original_df = pd.read_csv(uploaded_file)
    else:
        original_df = pd.read_excel(uploaded_file)
except Exception as exc:
    st.error(f"Unable to read this file: {exc}")
    st.stop()

if original_df.empty:
    st.warning("The uploaded file has no rows.")
    st.stop()

st.subheader("1. Dataset overview")
a, b, c, d = st.columns(4)
a.metric("Rows", f"{len(original_df):,}")
b.metric("Columns", f"{len(original_df.columns):,}")
b_missing = int(original_df.isna().sum().sum())
c.metric("Missing cells", f"{b_missing:,}")
d.metric("Duplicate rows", f"{int(original_df.duplicated().sum()):,}")

with st.expander("Preview original data", expanded=True):
    st.dataframe(original_df.head(100), use_container_width=True)

st.subheader("2. Cleaning options")
left, right = st.columns(2)
with left:
    missing_method = st.selectbox(
        "How should missing values be handled?",
        ["Keep missing values", "Remove rows with missing values", "Fill text with 'Unknown' and numbers with median"]
    )
with right:
    remove_duplicates = st.checkbox("Remove duplicate rows", value=True)

cleaned_df = original_df.copy()

if missing_method == "Remove rows with missing values":
    cleaned_df = cleaned_df.dropna()
elif missing_method == "Fill text with 'Unknown' and numbers with median":
    for col in cleaned_df.columns:
        if cleaned_df[col].isna().any():
            if pd.api.types.is_numeric_dtype(cleaned_df[col]):
                median_value = cleaned_df[col].median()
                cleaned_df[col] = cleaned_df[col].fillna(median_value if pd.notna(median_value) else 0)
            else:
                cleaned_df[col] = cleaned_df[col].fillna("Unknown")

if remove_duplicates:
    cleaned_df = cleaned_df.drop_duplicates()

# Trim extra spaces in text columns.
for col in cleaned_df.select_dtypes(include=["object"]).columns:
    cleaned_df[col] = cleaned_df[col].map(lambda value: value.strip() if isinstance(value, str) else value)

st.subheader("3. Cleaning results")
removed_rows = len(original_df) - len(cleaned_df)
remaining_missing = int(cleaned_df.isna().sum().sum())
x, y, z = st.columns(3)
x.metric("Rows removed", f"{removed_rows:,}")
y.metric("Remaining missing cells", f"{remaining_missing:,}")
z.metric("Cleaned rows", f"{len(cleaned_df):,}")

st.dataframe(cleaned_df.head(100), use_container_width=True)

st.subheader("4. Data quality visualisation")
missing_by_column = original_df.isna().sum().reset_index()
missing_by_column.columns = ["Column", "Missing values"]
if missing_by_column["Missing values"].sum() > 0:
    fig = px.bar(missing_by_column, x="Column", y="Missing values",
                 title="Missing values by column", color="Missing values",
                 color_continuous_scale="Blues")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.success("Great! No missing values were found in the original dataset.")

numeric_cols = cleaned_df.select_dtypes(include="number").columns.tolist()
if numeric_cols:
    selected_col = st.selectbox("Choose a numeric column to visualise", numeric_cols)
    fig2 = px.histogram(cleaned_df, x=selected_col, title=f"Distribution of {selected_col}",
                        color_discrete_sequence=["#3978c6"])
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.caption("No numeric columns are available for a distribution chart.")

st.subheader("5. Download your files")
csv_bytes = cleaned_df.to_csv(index=False).encode("utf-8-sig")
st.download_button("⬇️ Download cleaned CSV", data=csv_bytes,
                   file_name="cleaned_data.csv", mime="text/csv")

excel_buffer = BytesIO()
with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
    cleaned_df.to_excel(writer, index=False, sheet_name="Cleaned Data")
excel_buffer.seek(0)
st.download_button("⬇️ Download cleaned Excel", data=excel_buffer.getvalue(),
                   file_name="cleaned_data.xlsx",
                   mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

pdf_buffer = BytesIO()
pdf = canvas.Canvas(pdf_buffer, pagesize=A4)
width, height = A4
pdf.setTitle("CleanFlow Cleaning Report")
pdf.setFont("Helvetica-Bold", 18)
pdf.drawString(50, height - 55, "CleanFlow - Data Cleaning Report")
pdf.setFont("Helvetica", 10)
lines = [
    f"Source file: {uploaded_file.name}",
    f"Original rows: {len(original_df)}",
    f"Cleaned rows: {len(cleaned_df)}",
    f"Columns: {len(original_df.columns)}",
    f"Missing cells before cleaning: {b_missing}",
    f"Missing cells after cleaning: {remaining_missing}",
    f"Duplicate rows before cleaning: {int(original_df.duplicated().sum())}",
    f"Rows removed: {removed_rows}",
    f"Missing-value option: {missing_method}",
    f"Duplicate removal enabled: {'Yes' if remove_duplicates else 'No'}",
]
y_pos = height - 95
for line in lines:
    pdf.drawString(50, y_pos, line)
    y_pos -= 22
pdf.setFont("Helvetica-Bold", 12)
pdf.drawString(50, y_pos - 5, "Columns in dataset")
pdf.setFont("Helvetica", 10)
y_pos -= 28
for col_name in [str(col) for col in original_df.columns]:
    if y_pos < 55:
        pdf.showPage()
        y_pos = height - 55
        pdf.setFont("Helvetica", 10)
    pdf.drawString(60, y_pos, f"- {col_name[:90]}")
    y_pos -= 17
pdf.save()
pdf_buffer.seek(0)
st.download_button("⬇️ Download PDF cleaning report", data=pdf_buffer.getvalue(),
                   file_name="cleaning_report.pdf", mime="application/pdf")

st.caption("CleanFlow processes uploaded files during your app session. Download your cleaned file to keep a copy.")
