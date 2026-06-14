"""
dashboard/app.py
-----------------
A simple Streamlit dashboard that visualizes the results logged by
src/pipeline.py (data/processed_log.csv).

Run with: streamlit run dashboard/app.py
"""

import os
import pandas as pd
import streamlit as st

LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "processed_log.csv")

st.set_page_config(page_title="Smart Inbox Agent Dashboard", layout="wide")

st.title("📬 Smart Inbox Triage Dashboard")
st.caption("AI-powered email classification, summarization, and auto-drafting — at a glance.")

if not os.path.exists(LOG_PATH):
    st.warning(
        "No data yet! Run `python -m src.pipeline` first to process some emails."
    )
    st.stop()

df = pd.read_csv(LOG_PATH)
df["timestamp"] = pd.to_datetime(df["timestamp"])

# ---- Top-level stats ----
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Emails Processed", len(df))
col2.metric("Categories Found", df["category"].nunique())
col3.metric("Drafts Auto-Created", int(df["draft_created"].sum()))

# Rough estimate: assume each processed email saves ~3 minutes of manual triage
minutes_saved = len(df) * 3
col4.metric("Estimated Time Saved", f"{minutes_saved} min")

st.divider()

# ---- Category breakdown ----
st.subheader("Emails by Category")
category_counts = df["category"].value_counts()
st.bar_chart(category_counts)

st.divider()

# ---- Recent activity table ----
st.subheader("Recent Activity")
display_df = df.sort_values("timestamp", ascending=False)[
    ["timestamp", "sender", "subject", "category", "confidence", "summary", "draft_created"]
]
st.dataframe(display_df, use_container_width=True)

st.divider()

# ---- Summaries view ----
st.subheader("Email Summaries")
for _, row in display_df.iterrows():
    with st.expander(f"{row['subject']}  —  ({row['category']})"):
        st.write(f"**From:** {row['sender']}")
        st.write(f"**Summary:** {row['summary']}")
        st.write(f"**Draft reply created:** {'Yes' if row['draft_created'] else 'No'}")
