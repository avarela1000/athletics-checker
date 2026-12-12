import streamlit as st
from styles import load_css
from database import init_db, get_table, get_row_counts

st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

st.title("Our Dataset")
st.caption("DeVries Gym Management System")

st.divider()

# How the one raw sheet became three tables
st.subheader("From One Sign-In Sheet to Three Tables")

counts = get_row_counts()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Raw Sign-Ins", counts["raw_checkins"])
col2.metric("People", counts["people"])
col3.metric("Waivers", counts["waivers"])
col4.metric("Visits", counts["visits"])

st.caption(
    "raw_checkins is the sign-in sheet exactly as loaded. The migrations "
    "split it into people (one row per person), waivers (one row per "
    "signed waiver) and visits (one row per check-in). New check-ins on "
    "the website add to visits."
)

st.divider()

# Look at any table
st.subheader("Browse a Table")

labels = {
    "people": "people (cleaned)",
    "waivers": "waivers (cleaned)",
    "visits": "visits (cleaned)",
    "raw_checkins": "raw_checkins (the original sign-in sheet)",
}

table = st.selectbox(
    "Table",
    list(labels),
    format_func=lambda t: labels[t]
)

df = get_table(table)

st.dataframe(df, width="stretch", hide_index=True)
st.caption(f"{len(df)} rows")
