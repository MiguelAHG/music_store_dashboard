import sqlite3

import numpy as np
import pandas as pd
import streamlit as st

filepath = "data/Chinook_Sqlite.sqlite"

# Load raw SQL tables
def get_actual_table_names(conn: sqlite3.Connection) -> list[str]:
    """Return the real table names present in the connected sqlite file."""
    return pd.read_sql(
        "SELECT name FROM sqlite_master WHERE type='table'", conn
    )["name"].tolist()


# Standardized table names. Left is new name; right is original name in the sqlite file.
TABLE_NAMES = {
    "customer": "Customer",
    "employee": "Employee",
    "invoice": "Invoice",
    "invoice_line": "InvoiceLine",
    "track": "Track",
    "genre": "Genre",
    "album": "Album",
}


@st.cache_data
def load_raw_tables() -> dict[str, pd.DataFrame]:
    """Load all relevant Chinook tables into a dict of DataFrames."""
    conn = sqlite3.connect(filepath)

    tables = {
        key: pd.read_sql(f"SELECT * FROM {table_name}", conn)
        for key, table_name in TABLE_NAMES.items()
    }
    conn.close()
    return tables


# Scenario 1: Best-selling genres in the USA

@st.cache_data
def compute_usa_genre_sales():

    t = load_raw_tables()

    usa_customers = t["customer"].loc[t["customer"]["Country"] == "USA", ["CustomerId"]]

    usa_invoices = t["invoice"].merge(
        usa_customers, on="CustomerId", how="inner"
    )[["InvoiceId"]]

    usa_lines = t["invoice_line"].merge(
        usa_invoices, on="InvoiceId", how="inner"
    )

    usa_track_purchases = (
        usa_lines
        .merge(t["track"][["TrackId", "GenreId"]], on="TrackId", how="inner")
        .merge(t["genre"][["GenreId", "Name"]], on="GenreId", how="inner")
        .rename(columns={"Name": "genre"})
    )

    total_units = usa_track_purchases["Quantity"].sum()

    genre_sales = (
        usa_track_purchases
        .groupby("genre", as_index=False)
        .agg(
            number_sold=("Quantity", "sum"),
            total_sales=("UnitPrice", lambda s: np.nan),  # placeholder, replaced below
        )
    )

    # compute total sales per genre
    usa_track_purchases["line_total"] = (
        usa_track_purchases["UnitPrice"] * usa_track_purchases["Quantity"]
    )
    sales_totals = (
        usa_track_purchases
        .groupby("genre", as_index=False)["line_total"]
        .sum()
        .rename(columns={"line_total": "total_sales"})
    )

    genre_sales = genre_sales.drop(columns="total_sales").merge(sales_totals, on="genre")
    genre_sales["percentage_sold"] = (
        genre_sales["number_sold"] / total_units * 100
    ).round(2)
    genre_sales["total_sales"] = genre_sales["total_sales"].round(2)

    # Add rank in terms of percentage sold
    genre_sales = genre_sales.sort_values(
        ["percentage_sold"], ascending=False
    ).reset_index(drop=True).reset_index(drop=False).rename(columns={"index": "rank_percent_purchases"})

    genre_sales["rank_percent_purchases"] += 1

    genre_sales["rank_percent_purchases"] = genre_sales["rank_percent_purchases"].astype(str)

    suffix_dict = {
        "1": "st",
        "2": "nd",
        "3": "rd"
    }

    add_suffix_to_number = lambda r: (r + suffix_dict.get(r[-1], 'th') if r.zfill(2)[-2] != "1" else f"{r}th")
    
    genre_sales["rank_percent_purchases"] = genre_sales["rank_percent_purchases"].apply(add_suffix_to_number)

    # Add rank in terms of total sales
    genre_sales = genre_sales.sort_values(
        ["total_sales"], ascending=False
    ).reset_index(drop=True).reset_index(drop=False).rename(columns={"index": "rank_sales"})

    genre_sales["rank_sales"] += 1

    genre_sales["rank_sales"] = genre_sales["rank_sales"].astype(str)

    suffix_dict = {
        "1": "st",
        "2": "nd",
        "3": "rd"
    }

    add_suffix_to_number = lambda r: (r + suffix_dict.get(r[-1], 'th') if r.zfill(2)[-2] != "1" else f"{r}th")
    
    genre_sales["rank_sales"] = genre_sales["rank_sales"].apply(add_suffix_to_number)

    return genre_sales


# Scenario 2: Sales support agent performance

@st.cache_data
def compute_agent_customer():

    t = load_raw_tables()

    agents = t["employee"].loc[
        t["employee"]["Title"] == "Sales Support Agent",
        ["EmployeeId", "FirstName", "LastName", "BirthDate", "HireDate"],
    ].copy()
    agents["agent_name"] = agents["FirstName"] + " " + agents["LastName"]

    customer_totals = (
        t["invoice"]
        .groupby("CustomerId", as_index=False)["Total"]
        .sum()
        .rename(columns={"Total": "customer_total_purchases"})
    )

    customers = t["customer"][["CustomerId", "FirstName", "LastName", "SupportRepId"]].copy()
    customers["customer_name"] = customers["FirstName"] + " " + customers["LastName"]
    customers = customers.merge(customer_totals, on="CustomerId", how="left")
    customers["customer_total_purchases"] = customers["customer_total_purchases"].fillna(0)

    agent_customer = agents.merge(
        customers,
        left_on="EmployeeId",
        right_on="SupportRepId",
        how="left",
    )

    return agent_customer[
        ["EmployeeId", "agent_name", "BirthDate", "HireDate",
         "CustomerId", "customer_name", "customer_total_purchases"]
    ].rename(columns={"EmployeeId": "agent_id"})


@st.cache_data
def compute_agent_stats():

    ac = compute_agent_customer()
    total_all = ac["customer_total_purchases"].sum()

    stats = (
        ac.groupby(["agent_id", "agent_name"], as_index=False)
        .agg(
            number_customers=("CustomerId", "count"),
            sales_number=("customer_total_purchases", "sum"),
            average_per_customer=("customer_total_purchases", "mean"),
        )
    )
    stats["sales_percentage"] = (stats["sales_number"] / total_all * 100).round(2)
    stats["sales_number"] = stats["sales_number"].round(2)
    stats["average_per_customer"] = stats["average_per_customer"].round(2)

    return stats.sort_values("sales_number", ascending=False).reset_index(drop=True)


# Scenario 3: Sales by country

@st.cache_data
def compute_country_stats(min_customers_for_own_label = 2):

    t = load_raw_tables()

    country_invoices = t["invoice"].merge(
        t["customer"][["CustomerId", "Country"]], on="CustomerId", how="left"
    )

    country_customers = (
        country_invoices
        .groupby(["Country", "CustomerId"], as_index=False)["Total"]
        .sum()
        .rename(columns={"Total": "customer_total_purchase"})
    )

    counts = country_customers.groupby("Country")["CustomerId"].count()
    label_map = counts.apply(
        lambda n: n if n >= min_customers_for_own_label else -1
    )
    country_customers["country_label"] = country_customers["Country"].map(
        lambda c: c if counts[c] >= min_customers_for_own_label else "Other"
    )

    avg_order = (
        country_invoices
        .merge(
            country_customers[["Country", "country_label"]].drop_duplicates(),
            on="Country",
        )
        .groupby("country_label", as_index=False)["Total"]
        .mean()
        .rename(columns={"Total": "avg_order_value"})
    )

    country_stats = (
        country_customers
        .groupby("country_label", as_index=False)
        .agg(
            number_customers=("CustomerId", "count"),
            total_sales=("customer_total_purchase", "sum"),
            avg_sales_customer=("customer_total_purchase", "mean"),
        )
        .merge(avg_order, on="country_label")
    )

    for col in ["total_sales", "avg_sales_customer", "avg_order_value"]:
        country_stats[col] = country_stats[col].round(2)

    country_stats["is_other"] = (country_stats["country_label"] == "Other").astype(int)

    return country_stats.sort_values(
        ["is_other", "total_sales"], ascending=[True, False]
    ).reset_index(drop=True)


# Scenario 4: full album versus selected-set purchases

@st.cache_data
def compute_purchase_type():

    t = load_raw_tables()

    invoice_tracks_bought = t["invoice_line"].merge(
        t["track"][["TrackId", "AlbumId"]], on="TrackId", how="inner"
    )

    # Album associated with the first track bought on each invoice.
    invoice_album = (
        invoice_tracks_bought
        .groupby("InvoiceId", as_index=False)["AlbumId"]
        .min() # Take the smallest AlbumId. It technically does not matter whether you take the smallest or largest because what will matter later is whether the invoice exactly matches an album.
    )

    invoice_album = invoice_album.merge(
        t["invoice"][["InvoiceId", "Total"]], on="InvoiceId", how="left"
    ).rename(columns={"Total": "total_purchase"})

    full_album_tracks = t["track"][["TrackId", "AlbumId"]]

    results = []
    bought_groups = invoice_tracks_bought.groupby("InvoiceId")["TrackId"].apply(set)

    album_track_sets = full_album_tracks.groupby("AlbumId")["TrackId"].apply(set)

    # # for debug
    # st.write(invoice_album.tail())

    selected_set_with_full_album_count = 0
    total_selected_sets = 0

    for _, row in invoice_album.iterrows():
        # Force the keys back to integers to prevent lookup failure caused by float upcasting
        invoice_id = int(row["InvoiceId"])
        album_id = int(row["AlbumId"])

        bought_set = bought_groups.get(invoice_id, set())
        album_set = album_track_sets.get(album_id, set())

        if bought_set == album_set:
            purchase_type = "Full Album"
        else:
            purchase_type = "Selected Set"
            total_selected_sets += 1
            
            # Find all unique albums represented on this specific invoice
            albums_on_invoice = invoice_tracks_bought.loc[
                invoice_tracks_bought["InvoiceId"] == invoice_id, "AlbumId"
            ].unique()
            
            # Check if any of those albums have their entire track set fully contained inside bought_set
            contains_an_entire_album = False
            for checked_album_id in albums_on_invoice:
                target_album_set = album_track_sets.get(int(checked_album_id), set())
                if target_album_set and target_album_set.issubset(bought_set):
                    contains_an_entire_album = True
                    break
            
            if contains_an_entire_album:
                selected_set_with_full_album_count += 1

        results.append((invoice_id, purchase_type, row["total_purchase"]))

    invoice_purchase_type = pd.DataFrame(
        results, columns=["InvoiceId", "purchase_type", "total_purchase"]
    )

    total_invoices = len(invoice_purchase_type)
    total_sales = invoice_purchase_type["total_purchase"].sum()

    summary = (
        invoice_purchase_type
        .groupby("purchase_type", as_index=False)
        .agg(
            type_count=("InvoiceId", "count"),
            avg_sales_per_invoice=("total_purchase", "mean"),
            sales_number=("total_purchase", "sum"),
        )
    )
    summary["type_percentage"] = (summary["type_count"] / total_invoices * 100).round(2)
    summary["sales_percentage"] = (summary["sales_number"] / total_sales * 100).round(2)
    summary["avg_sales_per_invoice"] = summary["avg_sales_per_invoice"].round(2)
    summary["sales_number"] = summary["sales_number"].round(2)

    # The percentage will be returned alongside summary dataframe
    pct_selected_containing_album = (
        (selected_set_with_full_album_count / total_selected_sets * 100)
        if total_selected_sets > 0 else 0.0
    )

    return summary.sort_values("type_count", ascending=False).reset_index(drop=True), round(pct_selected_containing_album, 2)


# Home page KPIs

@st.cache_data
def compute_headline_kpis():

    t = load_raw_tables()
    genre_sales = compute_usa_genre_sales()

    return {
        "total_revenue": round(t["invoice"]["Total"].sum(), 2),
        "total_customers": t["customer"]["CustomerId"].nunique(),
        "total_invoices": t["invoice"]["InvoiceId"].nunique(),
        "top_genre_usa": genre_sales.iloc[0]["genre"],
        "top_genre_usa_share": genre_sales.iloc[0]["percentage_sold"],
    }
