import streamlit as st
from styles import load_css
from database import init_db, get_table, get_row_counts

st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

st.title("Our Dataset")
st.caption("DeVries Gym Management System")

st.divider()

# Row counts: raw (messy) vs. cleaned
st.subheader("Raw Data vs. Cleaned Data")

counts = get_row_counts()

col1, col2, col3 = st.columns(3)

col1.metric("Students", counts["students"],
            f"{counts['students'] - counts['raw_students']} from raw")
col2.metric("Waivers", counts["waivers"],
            f"{counts['waivers'] - counts['raw_waivers']} from raw")
col3.metric("Visits", counts["visits"],
            f"{counts['visits'] - counts['raw_visits']} from raw")

st.caption(
    "Raw tables are the CSV files exactly as loaded. The cleaning "
    "migrations remove duplicates, blank rows and unknown IDs, so the "
    "cleaned tables have fewer rows. New check-ins add to visits."
)

st.divider()

# Look at any table
st.subheader("Browse a Table")

labels = {
    "students": "students (cleaned)",
    "waivers": "waivers (cleaned)",
    "visits": "visits (cleaned)",
    "raw_students": "raw_students (messy, from raw/students.csv)",
    "raw_waivers": "raw_waivers (messy, from raw/waivers.csv)",
    "raw_visits": "raw_visits (messy, from raw/visits.csv)",
}

table = st.selectbox(
    "Table",
    list(labels),
    format_func=lambda t: labels[t]
)

df = get_table(table)

st.dataframe(df, width="stretch", hide_index=True)
st.caption(f"{len(df)} rows")
