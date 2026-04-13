# Executive Procurement Briefing

A Streamlit executive reporting app for extracting procurement insight from semi-structured Excel workbooks.

Default source file:

```text
Procurement Analysis Sample-no-PV.xlsx
```

This portfolio project turns limited workbook summaries into a polished executive briefing. It does not invent suppliers, regions, transactions, trends, or category detail when those fields are not available in the workbook cells.

## Project Focus

The sample workbook appears to be a BI demonstration file with much of its richer data stored in Power Pivot, pivot caches, or an embedded model. Python can access only a small summary surface, including hidden-sheet summaries such as Total Invoice by Region and aggregate Item Qty.

The app is designed to handle that reality well:

- extract visible workbook-cell summaries safely
- present sparse business data with low-cardinality visual fallbacks
- communicate data limitations without making the interface feel empty
- keep the experience executive-facing, concise, and recruiter-ready

## App Experience

- **Executive Briefing**: premium hero, source chips, KPI cards, concise executive summary, insight cards, visible spend footprint, and workbook structure card
- **Key Figures**: compact financial and volume signals, invoice-per-unit context, contribution markers, and cleaned extracted tables
- **Data Notes**: sheet inventory, extraction index, extracted table preview, parser assumptions, raw sheet preview, and workbook attribution

## Features

- Loads `Procurement Analysis Sample-no-PV.xlsx` by default
- Supports uploaded Excel and CSV files
- Scans visible and hidden sheets where Python can access them
- Detects summary tables and scalar summary values in semi-structured sheets
- Converts hidden-sheet workbook summaries into executive reporting views
- Uses compact spotlight cards when only one region or one aggregate item row is available
- Avoids fabricated procurement transactions, suppliers, regions, trends, or categories
- Ready for Streamlit Community Cloud deployment

## File Structure

```text
.
|-- app.py
|-- utils.py
|-- requirements.txt
|-- README.md
`-- .gitignore
```

## Run Locally

Create a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Push this project to GitHub.
2. Create a new Streamlit Community Cloud app.
3. Select the repository and branch.
4. Set `app.py` as the main file.
5. Deploy.

No database, authentication, Dockerfile, or secrets are required.

## Expected Input

The app is best suited for semi-structured procurement summary workbooks with patterns such as:

- `Row Labels` and `Total Invoice`
- `Region`, `Country`, or similar geography labels
- `Item Qty`, `Item Quantity`, `Qty`, or `Quantity`
- Small pivot-style summary tables
- Scalar summary values in visible or hidden sheets

CSV uploads are scanned as semi-structured summary sheets.

## Data Limitation Note

Some Excel sample workbooks rely on pivot caches, Power Pivot, charts, or embedded data models that are not fully accessible in Python-only deployments. This app extracts only what is available in workbook cells and keeps the reporting scope clear.

The current workbook info sheet states that the file and related data are provided by obviEnce for sample BI demonstration use.

## Screenshots

Add screenshots after deployment:

- Executive Briefing
- Key Figures
- Data Notes

## Example CV Bullet Points

- Built a Streamlit executive briefing app for extracting procurement insights from semi-structured Excel workbooks
- Designed low-cardinality visual fallbacks to present sparse business data cleanly and honestly
- Converted hidden-sheet workbook summaries into recruiter-ready executive reporting views
- Balanced business storytelling with technical transparency in a deployable analytics application
