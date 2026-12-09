import streamlit as st
import streamlit.components.v1 as components
from styles import load_css
from database import (
    init_db, get_dashboard_stats, get_students_inside, get_top_visitors
)

# Load styling
st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

# Header
header_col, clock_col = st.columns([3, 1])

with header_col:
    st.title("WWC Gym Dashboard")
    st.caption("Welcome to the DeVries Gym Management System")

with clock_col:
    clock_html = """
    <div style="font-family: sans-serif; color: #E8EDE9;">
        <div id="time" style="font-size: 28px; font-weight: bold;"></div>
        <div id="date" style="font-size: 13px; opacity: 0.8;"></div>
    </div>

    <script>
    function updateClock() {
        const now = new Date();

        document.getElementById('time').innerText =
            now.toLocaleTimeString('en-US', {
                hour: 'numeric',
                minute: '2-digit',
                second: '2-digit'
            });

        document.getElementById('date').innerText =
            now.toLocaleDateString('en-US', {
                weekday: 'long',
                month: 'long',
                day: 'numeric'
            });
    }

    setInterval(updateClock, 1000);
    updateClock();
    </script>
    """

    components.html(clock_html, height=65)

st.divider()

# Dashboard statistics
inside, visits_today, completed, missing = get_dashboard_stats()

st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Currently Checked In", inside)
col2.metric("Today's Visits", visits_today)
col3.metric("Completed Waivers", completed)
col4.metric("Missing Waivers", missing)

st.divider()

# Current attendance (current_occupancy view: visits + students + LEFT JOIN waivers)
st.subheader("Currently in the Gym")

students = get_students_inside()

if students.empty:
    st.info("No students are in the gym right now.")
else:
    st.dataframe(
        students,
        width="stretch",
        hide_index=True
    )

st.divider()

# Top gym users (CTE + GROUP BY)
st.subheader("Top Gym Users")

days = st.selectbox(
    "Time period",
    [7, 30, 90],
    index=1,
    format_func=lambda d: f"Last {d} days"
)

top = get_top_visitors(days)

if top.empty:
    st.info("No visits in this time period.")
else:
    st.dataframe(
        top,
        width="stretch",
        hide_index=True
    )
    st.caption(
        "Avg Minutes leaves out visits where the student forgot to sign out."
    )

st.divider()

# Waiver alerts
st.subheader("Attention Needed")

alert_col1, alert_col2 = st.columns(2)

with alert_col1:
    if missing == 0:
        st.success("Every student has signed their waiver.")
    elif missing == 1:
        st.warning("1 student is missing a waiver.")
    else:
        st.warning(f"{missing} students are missing waivers.")

with alert_col2:
    st.info("Visit Waiver Management to review outstanding waivers.")
