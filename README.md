# Chinook Sales Dashboard

A Streamlit dashboard analyzing the Chinook digital music store
database.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. If you have Streamlit installed, you can run the app from the terminal:
   ```
   streamlit run Home.py
   ```

4. The app opens in your browser at `http://localhost:8501`. Use the
   sidebar to navigate between the four analysis pages.

## Structure

- `main.py` : Home page with headline KPIs.
- `pages/` : One file per dashboard section.
- `utils/data_loader.py` : Loads and transforms Chinook tables.
- `utils/charts.py` : Altair chart building functions shared across pages.

