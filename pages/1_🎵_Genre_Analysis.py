import streamlit as st

from utils.data_loader import compute_usa_genre_sales
from utils.charts import genre_percentage_bar, genre_sales_volume_bar

st.set_page_config(page_title="Genre Analysis", page_icon="🎵", layout="wide")
st.title("🎵 Best-Selling Music Genres in the USA")

st.markdown(
    """

## Business question

Chinook signed a deal with a new record company offering four
albums with different genres: Hip-Hop, Alternative & Punk, Pop, and Blues. To save costs, Chinook will only add **3 of the 4**
albums to the store.

To decide which genres of albums to take, we show the popularities of genres by **% of USA purchases** and by **total dollar sales in the USA**.
"""
)

genre_df = compute_usa_genre_sales()

with st.container(border=True):

    # Interaction: let the viewer control how many genres are shown
    top_n = st.slider("Choose how many of the top genres to show:", min_value=5, max_value=len(genre_df), value=10)

    # "Show only 4 candidates" Checkbox 
    show_candidates_only = st.checkbox("Show only the 4 prospective signing candidates", value=False)

    # Filters
    genre_df = compute_usa_genre_sales()

    # Apply top N slice
    filtered_df = genre_df.head(top_n).copy()

    candidates = ["Hip Hop/Rap", "Alternative & Punk", "Pop", "Blues"]
    if show_candidates_only:
        filtered_df = genre_df[genre_df["genre"].isin(candidates)].copy()
        chart_title = "Popularity of 4 Candidate Genres with Chinook's USA Customers"
    else:
        chart_title = f"Popularity of Top {top_n} Genres with Chinook's USA Customers"

    recommended = ["Alternative & Punk", "Blues", "Pop"]

    st.subheader("📊 Percentage of USA Purchases")
    st.altair_chart(genre_percentage_bar(filtered_df, highlight_genres=recommended,
                                         chart_title=chart_title + " (by % of Purchases)"),
                    use_container_width=True)

    st.subheader("💰 Total Sales")
    st.altair_chart(
        genre_sales_volume_bar(
            filtered_df.sort_values("total_sales", ascending=False),
            highlight_genres=recommended,
            chart_title=chart_title + " (by Total Sales)"
        ),
        use_container_width=True
    )

st.info(
    "**Recommendation:** Add albums from **Alternative & Punk, Blues, and "
    "Pop** artists. These outsell Hip-Hop among USA customers, in terms of both % of USA purchases and total dollar sales."
    "\n\nHip-Hop/Rap has lower priority and can be added at a later date."
)

with st.expander("View underlying data"):
    st.dataframe(filtered_df, use_container_width=True)
