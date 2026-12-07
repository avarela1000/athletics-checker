
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
from styles import load_css

# Load styling
st.markdown(load_css(), unsafe_allow_html=True)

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
st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Currently Checked In", 18)
col2.metric("Today's Visits", 46)
col3.metric("Completed Waivers", 186)
col4.metric("Missing Waivers", 14)

st.divider()

# Current attendance
st.subheader("Currently in the Gym")

students = pd.DataFrame({
    "Student": [
        "Alex Smith",
        "Jordan Lee",
        "Sam Brown",
        "Taylor Wilson"
    ],
    "Student ID": [
        "001234",
        "001235",
        "001236",
        "001237"
    ],
    "Check-In Time": [
        "2:15 PM",
        "2:24 PM",
        "2:31 PM",
        "2:45 PM"
    ],
    "Status": [
        "Inside",
        "Inside",
        "Inside",
        "Inside"
    ]
})

st.dataframe(
    students,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Waiver alerts
st.subheader("Attention Needed")

alert_col1, alert_col2 = st.columns(2)

with alert_col1:
    st.warning("14 students are missing waivers.")

with alert_col2:
    st.info("Visit Waiver Management to review outstanding waivers.")
