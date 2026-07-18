import streamlit as st

from utils.data_loader import compute_headline_kpis

st.set_page_config(
    page_title="Chinook Sales Dashboard",
    page_icon="🎧",
    layout="wide",
)

st.title("🎧 Chinook Digital Music Store: Sales Dashboard")

st.markdown(
    """
This dashboard answers four business questions for the
management team of Chinook, a hypothetical online digital music store, using **Altair** for interactive visualization.

Use the sidebar to select a visualization.

- **Genre Analysis**: Which genres should Chinook prioritize for its next record deal?
- **Agent Performance**: Are any sales support agents outperforming or underperforming the others?
- **Country Sales**: Where should Chinook focus its marketing?
- **Purchase Type**: Should Chinook keep buying full albums, or switch to licensing individual tracks?
"""
)

st.divider()

kpis = compute_headline_kpis()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${kpis['total_revenue']:,.2f}")
col2.metric("Total Customers", f"{kpis['total_customers']:,}")
col3.metric("Total Invoices", f"{kpis['total_invoices']:,}")
col4.metric(
    "Top USA Genre",
    kpis["top_genre_usa"],
    f"{kpis['top_genre_usa_share']:.1f}% of purchases",
)
