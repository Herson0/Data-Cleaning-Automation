# CleanFlow – Data Cleaning & Reporting Automation

A simple Streamlit application for cleaning CSV and Excel datasets and generating a downloadable cleaning report.

## Features
- Upload CSV and Excel files
- Preview uploaded data
- Detect missing values and duplicate rows
- Remove duplicates and handle missing values
- Trim extra spaces in text columns
- View data quality charts
- Download cleaned CSV, Excel, and PDF report

## Run locally

1. Extract the project ZIP.
2. Open a terminal in the `CleanFlow` folder.
3. Create and activate a virtual environment (optional but recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Start the application:

```bash
streamlit run app.py
```

The app will open in your browser.

## Deploy
Push the project files to a GitHub repository, then create a new app in Streamlit Community Cloud using `app.py` as the main file.

## Notes
- Uploaded files are processed in the running app session; download the cleaned output to save it.
- For Excel `.xls` files, `xlrd` is included as a dependency.
