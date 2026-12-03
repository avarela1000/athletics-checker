
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from styles import load_css

st.markdown(load_css(), unsafe_allow_html=True)

st.title("Attendance History")
st.caption("DeVries Gym Management System")

st.divider()

# Sample attendance records
if "attendance" not in st.session_state:
    st.session_state.attendance = [
        {
            "Name": "Alex Smith",
            "Type": "Student",
            "Action": "Check In",
            "ID": "001234",
            "Time": datetime.now() - timedelta(minutes=15)
        },
        {
            "Name": "Jordan Lee",
            "Type": "Student",
            "Action": "Check Out",
            "ID": "001235",
            "Time": datetime.now() - timedelta(minutes=35)
        },
        {
            "Name": "Chris Johnson",
            "Type": "Guest",
            "Action": "Check In",
            "ID": "Guest 1",
            "Time": datetime.now() - timedelta(minutes=50)
        }
    ]

# Page overview
st.subheader("Attendance Overview")

total_records = len(st.session_state.attendance)

col1, col2, col3 = st.columns(3)

col1.metric("Total Records", total_records)

col2.metric(
    "Check Ins",
    sum(
        record["Action"] == "Check In"
        for record in st.session_state.attendance
    )
)

col3.metric(
    "Check Outs",
    sum(
        record["Action"] == "Check Out"
        for record in st.session_state.attendance
    )
)

st.divider()

# Filters
st.subheader("Filter Records")

col1, col2 = st.columns(2)

with col1:
    selected_type = st.selectbox(
        "Visitor Type",
        ["All", "Student", "Guest"]
    )

with col2:
    selected_action = st.selectbox(
        "Attendance Action",
        ["All", "Check In", "Check Out"]
    )

# Convert records into a dataframe
history = pd.DataFrame(st.session_state.attendance)

if not history.empty:

    if selected_type != "All":
        history = history[history["Type"] == selected_type]

    if selected_action != "All":
        history = history[history["Action"] == selected_action]

    # Format timestamps
    history["Time"] = pd.to_datetime(
        history["Time"]
    ).dt.strftime("%b %d, %Y - %I:%M %p")

    history = history.sort_values(
        "Time",
        ascending=False
    )

    st.divider()
    st.subheader("Attendance Records")

    st.dataframe(
        history,
        use_container_width=True,
        hide_index=True
    )

    st.caption(f"Showing {len(history)} records")

else:
    st.info("No attendance records available yet.")
