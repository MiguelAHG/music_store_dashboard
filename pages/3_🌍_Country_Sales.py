import streamlit as st

from utils.data_loader import compute_country_stats
from utils.charts import country_scatter

st.set_page_config(page_title="Country Sales", page_icon="🌍", layout="wide")
st.title("🌍 Chinook Sales by Country")

st.markdown(
    """
### Business question

On which country should should Chinook focus its marketing efforts next? This can be answered by the average sales per customer.

Note that countries with only one customer are grouped into **"Other"** for readability.
"""
)

country_df = compute_country_stats()

with st.container(border=True):

    # Interaction: toggle Other, and set a minimum customer threshold
    include_other = st.checkbox("Include 'Other' (single-customer countries)", value=False)

    min_customers = st.slider(
        "Minimum customers per country shown",
        min_value=1,
        max_value=int(country_df["number_customers"].max()),
        value=1,
    )

    display_df = country_df.copy()
    if not include_other:
        display_df = display_df[display_df["country_label"] != "Other"]
    display_df = display_df[display_df["number_customers"] >= min_customers]

    st.altair_chart(country_scatter(display_df), use_container_width=True)

    st.markdown(
        """
    - If a country is more to the right, there are more customers.
    - If a country is higher up, there are more total sales.
    - If a country has a point color closer to yellow, its customers pay more on average.
    """
    )

top_by_volume = country_df.loc[country_df["country_label"] != "Other"].iloc[0]
top_by_value = country_df.loc[country_df["country_label"] != "Other"].sort_values(
    "avg_sales_customer", ascending=False
).iloc[0]

st.info(
    f"**Recommendation:** {top_by_volume['country_label']} has the most "
    "customers and highest total sales; it is a proven market.\n\nBut "
    f"**{top_by_value['country_label']}** has the highest average sales per "
    f"customer (${top_by_value['avg_sales_customer']:.2f}), suggesting it's "
    "worth expanding into."
)

with st.expander("View underlying data"):
    st.dataframe(display_df, use_container_width=True)
