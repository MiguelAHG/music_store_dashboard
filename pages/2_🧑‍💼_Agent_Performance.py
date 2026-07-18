import streamlit as st

from utils.data_loader import compute_agent_customer, compute_agent_stats
from utils.charts import agent_boxplot, agent_sales_bar

st.set_page_config(page_title="Agent Performance", page_icon="🧑‍💼", layout="wide")
st.title("🧑‍💼 Sales Support Agent Performance")

st.markdown(
    """
### Business question

Chinook wants to know if any of its 3 sales support agents is
outperforming the others, and whether performance can be explained by
number of customers or other factors.
"""
)

agent_stats = compute_agent_stats()
agent_customer = compute_agent_customer()

with st.container(border=True):

    # Interaction: filter which agents to compare
    selected_agents = st.multiselect(
        "Compare agents",
        options=agent_stats["agent_name"].tolist(),
        default=agent_stats["agent_name"].tolist(),
    )

    filtered_stats = agent_stats[agent_stats["agent_name"].isin(selected_agents)]
    filtered_customer = agent_customer[agent_customer["agent_name"].isin(selected_agents)]

    col1, col2 = st.columns(2)
    with col1:
        st.altair_chart(agent_sales_bar(filtered_stats), use_container_width=True)
    with col2:
        st.altair_chart(agent_boxplot(filtered_customer), use_container_width=True)

    st.markdown(
        """
    The boxplot shows the spread of an agent's customers' individual numbers of purchases.
    
    Even though one agent may have the highest **total sales**, the **spread of individual customer purchases** should also be inspected, since agents may have different numbers of customers.
    """
    )

top_agent = agent_stats.iloc[0]
st.info(
    f"**Finding:** {top_agent['agent_name']} has the highest total sales "
    f"({top_agent['sales_percentage']:.1f}% of all sales), but the average "
    "sales per customer is very close (within 2 dollars) across all three agents."
    "\n\n"
    "In fact, Steve Johnson has the highest sales per customer despite having the lowest total sales, which can be attributed to the fact that he has the least number of customers, 18."
    "\n\n"
    "However, because the sales spread is similar for all agents, we cannot "
    "conclusively say any single agent is outperforming the others based on "
    "sales figures alone."
)

with st.expander("View underlying data"):
    st.dataframe(filtered_stats, use_container_width=True)
