import streamlit as st
import streamlit.components.v1 as components
from styles import load_css
from database import init_db, get_dashboard_stats, get_students_inside

# Load styling
st.markdown(load_css(), unsafe_allow_html=True)

# Make sure the tables exist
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

# Dashboard statistics (SELECT COUNT / SUM)
inside, visits_today, completed, missing = get_dashboard_stats()

st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Currently Checked In", inside)
col2.metric("Today's Visits", visits_today)
col3.metric("Completed Waivers", completed)
col4.metric("Missing Waivers", missing)

st.divider()

# Current attendance (students WHERE inside = 1)
st.subheader("Currently in the Gym")

students = get_students_inside()

if students.empty:
    st.info("No students are in the gym right now.")
else:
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
    if missing == 0:
        st.success("Every student has signed their waiver.")
    elif missing == 1:
        st.warning("1 student is missing a waiver.")
    else:
        st.warning(f"{missing} students are missing waivers.")

with alert_col2:
    st.info("Visit Waiver Management to review outstanding waivers.")
