import json
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px

EVENT_FILE = Path("data/events.jsonl")

st.set_page_config(page_title="Ad Analytics Demo", layout="wide")

st.title("Ad Analytics Dashboard")
st.caption("Demo dashboard based on Playwright-generated ad impressions and clicks.")

if not EVENT_FILE.exists():
    st.warning("No event data found yet. Run the Playwright tests first.")
    st.stop()

rows = []
with EVENT_FILE.open("r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            rows.append(json.loads(line))

df = pd.DataFrame(rows)

if df.empty:
    st.warning("Event file is empty.")
    st.stop()

df["timestamp"] = pd.to_datetime(df["timestamp"])

impressions = df[df["event_type"] == "ad_impression"]
clicks = df[df["event_type"] == "ad_click"]

total_impressions = len(impressions)
total_clicks = len(clicks)
ctr = total_clicks / total_impressions if total_impressions else 0

col1, col2, col3 = st.columns(3)

col1.metric("Total impressions", total_impressions)
col2.metric("Total clicks", total_clicks)
col3.metric("CTR", f"{ctr:.2%}")

st.divider()

st.subheader("Clicks by ad")
clicks_by_ad = clicks.groupby("ad_id").size().reset_index(name="clicks")
st.dataframe(clicks_by_ad, use_container_width=True)

if not clicks_by_ad.empty:
    fig = px.bar(clicks_by_ad, x="ad_id", y="clicks", title="Clicks by Ad")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("CTR by ad")

impression_counts = impressions.groupby("ad_id").size().reset_index(name="impressions")
click_counts = clicks.groupby("ad_id").size().reset_index(name="clicks")

ad_summary = impression_counts.merge(click_counts, on="ad_id", how="left")
ad_summary["clicks"] = ad_summary["clicks"].fillna(0).astype(int)
ad_summary["ctr"] = ad_summary["clicks"] / ad_summary["impressions"]

st.dataframe(ad_summary, use_container_width=True)

st.subheader("User segment breakdown")

segment_summary = (
    df.groupby(["user_type", "event_type"])
    .size()
    .reset_index(name="events")
)

st.dataframe(segment_summary, use_container_width=True)

fig2 = px.bar(
    segment_summary,
    x="user_type",
    y="events",
    color="event_type",
    barmode="group",
    title="Events by User Type"
)

st.plotly_chart(fig2, use_container_width=True)

st.subheader("Meaningful notes")

best_ad = None
if not ad_summary.empty:
    best_row = ad_summary.sort_values("ctr", ascending=False).iloc[0]
    best_ad = best_row["ad_id"]

    st.success(
        f"Best-performing ad by CTR is `{best_ad}` "
        f"with CTR `{best_row['ctr']:.2%}`."
    )

if total_impressions > 0 and total_clicks == 0:
    st.warning(
        "There are impressions but no clicks. The ads may be visible, "
        "but the call-to-action may not be attractive."
    )

if total_clicks > 0:
    st.info(
        "The click pipeline works end-to-end: browser action → frontend tracking "
        "→ backend event logging → dashboard aggregation."
    )

st.subheader("Raw events")
st.dataframe(df.sort_values("timestamp", ascending=False), use_container_width=True)