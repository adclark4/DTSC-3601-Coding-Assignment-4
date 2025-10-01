# 04_app.py — Streamlit app to display AJR album streams from Supabase
import os
import pandas as pd
import plotly.express as px
import streamlit as st
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
TABLE_NAME = os.getenv("TABLE_NAME", "ajr_albums_streams")

st.set_page_config(page_title="AJR Spotify Album Streams", layout="wide")
st.title("AJR Spotify Album Streams")

@st.cache_resource
def init_supabase():
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        raise RuntimeError("Missing SUPABASE_URL or SUPABASE_ANON_KEY in environment.")
    return create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

sb = init_supabase()

@st.cache_data(ttl=300, show_spinner=True)
def load_data():
    res = sb.table(TABLE_NAME).select("*").limit(1000).execute()
    df = pd.DataFrame(res.data or [])
    if df.empty:
        return df
    if "streams" in df.columns:
        df["streams"] = pd.to_numeric(df["streams"], errors="coerce").fillna(0).astype(int)
    if "daily" in df.columns:
        df["daily"] = pd.to_numeric(df["daily"], errors="coerce")
    if "album" in df.columns:
        df["album"] = df["album"].astype(str).str.strip()
    return df

df = load_data()

if df is None or df.empty:
    st.info("No records found. Run 01 → 02 → 03 to load data into Supabase.")
    st.stop()

df_sorted = df.sort_values("streams", ascending=False).reset_index(drop=True)

# Data table
st.subheader("Album Streams (Table)")
st.dataframe(
    df_sorted[[c for c in ["album", "streams", "daily", "extracted_at", "source_url"] if c in df_sorted.columns]],
    use_container_width=True,
)

# Horizontal bar chart
st.subheader("Streams by Album")
bar_fig = px.bar(
    df_sorted.sort_values("streams", ascending=True),
    x="streams",
    y="album",
    orientation="h",
    text="streams",
    labels={"streams": "Total Streams", "album": "Album"},
    title="AJR Album Streams (Descending)",
)
bar_fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
bar_fig.update_layout(
    height=700,
    margin=dict(l=20, r=20, t=60, b=20),
    yaxis=dict(title="", categoryorder="total ascending"),
)
st.plotly_chart(bar_fig, use_container_width=True)

# Donut chart
st.subheader("Share of Total Streams (Donut Chart)")
donut_fig = px.pie(
    df_sorted,
    names="album",
    values="streams",
    hole=0.4,
    title="AJR Album Share of Total Streams",
)
donut_fig.update_traces(textinfo="percent+label")
donut_fig.update_layout(height=600, margin=dict(l=10, r=10, t=60, b=10))
st.plotly_chart(donut_fig, use_container_width=True)
