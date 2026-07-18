import pandas as pd
import numpy as np
import altair as alt

# Scenario 1 genres

def genre_percentage_bar(df, highlight_genres = None, chart_title = None):

    df = df.copy().sort_values("percentage_sold", ascending = False)
    if highlight_genres:
        df["is_recommended"] = df["genre"].isin(highlight_genres)
    else:
        df["is_recommended"] = False

    # here are the candidate genres, we make a newline-separated annotation string
    candidate_genres = ["Hip Hop/Rap", "Alternative & Punk", "Pop", "Blues"]
    
    def build_annotation(row):
        if row["genre"] not in candidate_genres:
            return ""
        
        pct = row["percentage_sold"]
        # pct_str = f"{pct:.1%}" if pct <= 1 else f"{pct}%"
        pct_str = f"{pct}%"
        pct_str = f"Popularity: {pct_str}"
        rec_str = "RECOMMENDED" if row["is_recommended"] else "NOT RECOMMENDED"
        
        return f"Candidate:\n{row['genre']}\n{pct_str}\nRank: {row['rank_percent_purchases']}\n{rec_str}"

    df["annotation"] = df.apply(build_annotation, axis=1)

    base = alt.Chart(df)

    bars = base.mark_bar().encode(
        x=alt.X("genre:N", title="Music Genre", sort="-y"),
        y=alt.Y("percentage_sold:Q", title="% of USA Purchases",
                scale=alt.Scale(domain=[0, 30])),
        color=alt.condition(
            alt.datum.is_recommended,
            alt.value("#e45756"),
            alt.value("#4C78A8")
        ),
        tooltip=[
            alt.Tooltip("genre:N", title="Genre"),
            alt.Tooltip("number_sold:Q", title="Units Sold"),
            alt.Tooltip("percentage_sold:Q", title="% of Purchases"),
            alt.Tooltip("total_sales:Q", title="Total Sales (USD)", format="$.2f"),
            alt.Tooltip("rank_percent_purchases:N", title="Rank among Genres by % of USA Purchases")
        ],
    )

    annotations = base.mark_text(
        align="center",
        baseline="bottom",
        dy=-85,
        fontSize=14,
        # fontWeight="bold",
        lineBreak="\n",
        tooltip=False
    ).encode(
        x=alt.X("genre:N", sort="-y"),
        y=alt.Y("percentage_sold:Q"),
        text="annotation:N"
    )

    return (
        (bars + annotations)
        .properties(
            title=chart_title,
            height=350,
        )
        .configure_axisX(labelAngle=30)
        .interactive()
    )

def genre_sales_volume_bar(df, highlight_genres = None, chart_title = None):

    df = df.copy().sort_values("total_sales", ascending = False)
    if highlight_genres:
        df["is_recommended"] = df["genre"].isin(highlight_genres)
    else:
        df["is_recommended"] = False

    candidate_genres = ["Hip Hop/Rap", "Alternative & Punk", "Pop", "Blues"]
    
    def build_annotation(row):
        if row["genre"] not in candidate_genres:
            return ""
        
        show_str = row["total_sales"]
        show_str = f"Sales: USD {show_str}"
        rec_str = "RECOMMENDED" if row["is_recommended"] else "NOT RECOMMENDED"
        
        return f"Candidate:\n{row['genre']}\n{show_str}\nRank: {row['rank_sales']}\n{rec_str}"

    df["annotation"] = df.apply(build_annotation, axis=1)

    base = alt.Chart(df)

    bars = base.mark_bar().encode(
        x=alt.X("genre:N", title="Music Genre", sort="-y"),
        y=alt.Y("total_sales:Q", title="Total Sales in the USA (USD)",
                scale=alt.Scale(domain=[0, 150])),
        color=alt.condition(
            alt.datum.is_recommended,
            alt.value("#e45756"),
            alt.value("#4C78A8")
        ),
        tooltip=[
            alt.Tooltip("genre:N", title="Genre"),
            alt.Tooltip("number_sold:Q", title="Units Sold"),
            alt.Tooltip("percentage_sold:Q", title="% of Purchases"),
            alt.Tooltip("total_sales:Q", title="Total Sales (USD)", format="$.2f"),
            alt.Tooltip("rank_sales:N", title="Rank among Genres by Total Sales")
        ],
    )

    annotations = base.mark_text(
        align="center",
        baseline="bottom",
        dy=-80,
        fontSize=14,
        # fontWeight="bold",
        lineBreak="\n",
        tooltip=False
    ).encode(
        x=alt.X("genre:N", sort="-y"),
        y=alt.Y("total_sales:Q"),
        text="annotation:N"
    )

    return (
        (bars + annotations)
        .properties(
            title=chart_title,
            height=350,
        )
        .configure_axisX(labelAngle=30)
        .interactive()
    )


# Scenario 2 agent performance


def agent_boxplot(df):
    
    # Calculate the mean and variance per agent for text layer
    stats_df = (
        df.groupby("agent_name")["customer_total_purchases"]
        .agg(
            mean_val="mean",
            var_val="std" 
        )
        .reset_index()
    )
    
    stats_df["annotation_lines"] = stats_df.apply(
        lambda r: f"USD {r['mean_val']:.2f}\nper customer.\nDeviation: {r['var_val']:.2f}", 
        axis=1
    )

    # Base chart for the distribution boxplot
    boxplot_base = alt.Chart(df).encode(
        x=alt.X("agent_name:N", title="Sales Agent", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("customer_total_purchases:Q", title="Customer Average Purchase Value (USD)",
                scale = alt.Scale(domain=[0,55])
                )
    )
    
    boxplot_layer = boxplot_base.mark_boxplot(extent="min-max").encode(
        # color=alt.Color("agent_name:N", legend=None)
    )

    # Secondary text layer for mean, deviation
    text_layer = (
        alt.Chart(stats_df)
        .mark_text(
            align="center",
            baseline="bottom",
            dy=50,
            # fontWeight="bold",
            fontSize=14,
            lineHeight=18,
            color="#4a4a4a",
            lineBreak="\n",
            tooltip=False
        )
        .encode(
            x=alt.X("agent_name:N", title = "Sales Agent"),
            y=alt.Y("mean_val:Q"),
            text="annotation_lines:N"
        )

    )

    return (
        (boxplot_layer + text_layer)
        .properties(title="Spread of Customer Purchases per Agent", height=400)
    )


def agent_sales_bar(df):
    
    # Create the two lines of text for the annotation
    df = df.copy()
    df["sales_line"] = df["sales_number"].apply(lambda val: f"${val:,.2f}")
    df["cust_line"] = df["number_customers"].apply(lambda val: f"{int(val)} customers")
    
    # Combine them into a linebreak-separated string
    df["annotation_array"] = df.apply(lambda r: f'{r["sales_line"]}\n{r["cust_line"]}', axis=1)

    base = (
        alt.Chart(df)
        .encode(
            x=alt.X("agent_name:N", title="Sales Agent", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("sales_number:Q", title="Total Sales (USD)"),
        )
    )

    # The original bar layer
    bars = base.mark_bar().encode(
        # color=alt.Color("agent_name:N", legend=None)
    )

    text = base.mark_text(
        align="center",
        baseline="bottom",
        dy=-20,    
        # fontWeight="bold",
        fontSize=14,
        lineHeight=13, 
        lineBreak="\n",
        tooltip=False
    ).encode(
        text="annotation_array:N" 
    )

    return (
        (bars + text)
        .properties(title="Total Sales by Support Agent", height=400)
    )


# Scenario 3 country sales


def country_scatter(df):

    # Make specific annotation column for the Czech Republic
    df = df.copy()
    df["callout_label"] = df.apply(
        lambda r: "Czech Republic\nhas the highest spend\nper customer!" if r["country_label"] == "Czech Republic" else "",
        axis=1
    )

    base = (
        alt.Chart(df)
        .mark_point(size=300, filled=True)
        .encode(
            x=alt.X("number_customers:Q", title="Number of Customers"),
            y=alt.Y("total_sales:Q", title="Total Sales (USD)"),
        )
    )

    points = base.encode(
        color=alt.Color("avg_sales_customer:Q", title="Avg Sales per Customer (USD)",
                        # scale=alt.Scale(scheme="viridis")),
                        scale=alt.Scale(scheme="redblue", reverse=True)),
        tooltip=[
            alt.Tooltip("country_label:N", title="Country"),
            alt.Tooltip("number_customers:Q", title="# Customers"),
            alt.Tooltip("total_sales:Q", title="Total Sales", format="$.2f"),
            alt.Tooltip("avg_sales_customer:Q", title="Avg per Customer", format="$.2f"),
            alt.Tooltip("avg_order_value:Q", title="Avg Order Value", format="$.2f"),
        ],
    )

    # country label text layer in general
    text = base.mark_text(align="right", dy=-12, dx=-5).encode(
        text="country_label:N"
    )

    # Text layer for the Czech Republic
    highlight_text = base.mark_text(
        align="center",
        dx = -40,
        dy=-70,          
        fontWeight="bold",
        fontSize=11,
        color="#e45756", 
        lineBreak="\n"
    ).encode(
        text="callout_label:N"
    )

    return (
        (points + text + highlight_text)
        .properties(title="Chinook Sales by Country", height=400)
        .interactive()
    )


# Scenario 4 purchase type


def purchase_type_donut(df, value_col, title):

    return (
        alt.Chart(df)
        .mark_arc(innerRadius=60)
        .encode(
            theta=alt.Theta(f"{value_col}:Q"),
            color=alt.Color("purchase_type:N", title="Purchase Type"),
            tooltip=[
                alt.Tooltip("purchase_type:N", title="Type"),
                alt.Tooltip(f"{value_col}:Q", title=title),
            ],
        )
        .properties(title=title, height=300)
    )


def purchase_type_avg_bar(df):
    base = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("purchase_type:N", title="Purchase Type"),
            y=alt.Y("avg_sales_per_invoice:Q", title="Average Sales per Invoice (USD)"),
            tooltip=[
                alt.Tooltip("purchase_type:N", title="Type"),
                alt.Tooltip("avg_sales_per_invoice:Q", title="Avg Sales/Invoice", format="$.2f"),
            ],
        )
    )
    text = base.mark_text(align="center", dy=-8).encode(
        text=alt.Text("avg_sales_per_invoice:Q", format="$.2f")
    )
    return (base + text).properties(title="Average Sales per Invoice by Purchase Type", height=300)
