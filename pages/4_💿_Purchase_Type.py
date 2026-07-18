import streamlit as st

from utils.data_loader import compute_purchase_type
from utils.charts import purchase_type_donut, purchase_type_avg_bar

st.set_page_config(page_title="Purchase Type", page_icon="💿", layout="wide")
st.title("💿 Full Album vs. Selected Set Purchases")

st.markdown(
    """
### Business question

Chinook currently buys **full albums** from record companies.
Should it switch to buying only the **most popular individual tracks**
instead? This depends on which purchase type customers actually prefer.
"""
)

purchase_df, pct_overlap = compute_purchase_type()

with st.container(border=True):

    # Interaction: toggle between viewing by invoice count or by dollar sales
    metric_choice = st.radio(
        "View proportions by:",
        options=["Number of Invoices", "Dollar Sales"],
        horizontal=True,
    )

    col1, col2 = st.columns(2)

    with col1:
        if metric_choice == "Number of Invoices":
            st.altair_chart(
                purchase_type_donut(purchase_df, "type_percentage", "% of Invoices"),
                use_container_width=True,
            )
        else:
            st.altair_chart(
                purchase_type_donut(purchase_df, "sales_percentage", "% of Sales"),
                use_container_width=True,
            )

    with col2:
        st.altair_chart(purchase_type_avg_bar(purchase_df), use_container_width=True)

selected_set = purchase_df.loc[purchase_df["purchase_type"] == "Selected Set"].iloc[0]
full_album = purchase_df.loc[purchase_df["purchase_type"] == "Full Album"].iloc[0]

st.info(
    f"**Recommendation:** Selected Sets account for nearly "
    f"{selected_set['type_percentage']:.0f}% of invoices and "
    f"{selected_set['sales_percentage']:.0f}% of total sales. "
    f"Also, full Albums earn "
    f"USD {full_album['avg_sales_per_invoice']:.2f} per invoice, whereas Selected Sets earn "
    f"USD {selected_set['avg_sales_per_invoice']:.2f} per invoice. "
    "Chinook should shift to buying only the most popular individual tracks "
    "from record companies rather than full albums."
)

#
st.write("---")
st.subheader("Selected Set Overlap")

col_kpi1, col_kpi2 = st.columns(2)
with col_kpi1:
    st.metric(
        label="Selected Sets Containing at least 1 Full Album",
        value=f"{pct_overlap}%",
        help="Percentage of Selected Set invoices that happened to include all of the music from at least one album, plus other individual tracks."
    )

with st.expander("View underlying data"):
    st.dataframe(purchase_df, use_container_width=True)
