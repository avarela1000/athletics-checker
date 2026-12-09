import streamlit as st
from styles import load_css
from database import init_db, get_visit_counts, get_visit_history

st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

st.title("Attendance History")
st.caption("DeVries Gym Management System")

st.divider()

# Page overview
st.subheader("Attendance Overview")

total_visits, still_inside, auto_closed = get_visit_counts()

col1, col2, col3 = st.columns(3)

col1.metric("Total Visits", total_visits)
col2.metric("Still Inside", still_inside)
col3.metric("Forgot to Sign Out", auto_closed)

st.divider()

# Filters
st.subheader("Filter Records")

col1, col2 = st.columns(2)

with col1:
    selected_status = st.selectbox(
        "Visit Status",
        ["All", "Still Inside", "Checked Out"]
    )

with col2:
    search = st.text_input(
        "Search",
        placeholder="Search by name or ID"
    )

if total_visits > 0:

    # SELECT ... FROM visits JOIN students WHERE ... ORDER BY check_in_time DESC
    history = get_visit_history(selected_status, search)

    st.divider()
    st.subheader("Attendance Records")

    st.dataframe(
        history,
        width="stretch",
        hide_index=True
    )

    st.caption(f"Showing {len(history)} of {total_visits} visits")

else:
    st.info("No attendance records available yet.")
