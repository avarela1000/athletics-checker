import streamlit as st
from styles import load_css
from database import init_db, get_attendance_counts, get_attendance_history

st.markdown(load_css(), unsafe_allow_html=True)

# Make sure the tables exist and the sample records are loaded
init_db()

st.title("Attendance History")
st.caption("DeVries Gym Management System")

st.divider()

# Page overview (SELECT COUNT / SUM)
st.subheader("Attendance Overview")

total_records, check_ins, check_outs = get_attendance_counts()

col1, col2, col3 = st.columns(3)

col1.metric("Total Records", total_records)
col2.metric("Check Ins", check_ins)
col3.metric("Check Outs", check_outs)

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

if total_records > 0:

    # SELECT ... WHERE visitor_type = ? AND action = ? ORDER BY time DESC
    history = get_attendance_history(selected_type, selected_action)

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
