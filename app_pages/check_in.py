import streamlit as st
from styles import load_css
from database import (
    init_db, normalize_id, check_in_student, check_out_student,
    get_students_inside, get_dashboard_stats
)

st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

st.title("Check In / Check Out")
st.caption("DeVries Gym Management System")

st.divider()

inside, visits_today, _, _ = get_dashboard_stats()

col1, col2 = st.columns(2)
col1.metric("Currently Inside", inside)
col2.metric("Today's Visits", visits_today)

st.divider()

# Check in or out by ID
st.subheader("Scan or Type a Student ID")

with st.form("check_in_form", clear_on_submit=True):

    student_id = st.text_input(
        "Student ID Number",
        placeholder="Enter student ID"
    )

    in_col, out_col = st.columns(2)

    with in_col:
        check_in = st.form_submit_button("Check In", width="stretch")

    with out_col:
        check_out = st.form_submit_button("Check Out", width="stretch")

if check_in or check_out:

    clean_id = normalize_id(student_id)

    if clean_id is None:
        st.error("Student ID must be numbers only, up to 6 digits.")

    else:
        if check_in:
            ok, message = check_in_student(clean_id)    # INSERT INTO visits
        else:
            ok, message = check_out_student(clean_id)   # UPDATE visits

        if ok:
            st.success(message)
        else:
            st.error(message)

st.divider()

# Quick check-out list
st.subheader("Currently in the Gym")

people = get_students_inside()

if people.empty:
    st.info("No students are in the gym right now.")

else:
    st.dataframe(people, width="stretch", hide_index=True)

    choice = st.selectbox(
        "Check out a student",
        people["Student ID"],
        format_func=lambda sid: (
            people.loc[people["Student ID"] == sid, "Student"].iloc[0]
            + f" ({sid})"
        )
    )

    if st.button("Check Out Selected Student", width="stretch"):
        ok, message = check_out_student(choice)
        if ok:
            st.success(message)
            st.rerun()
        else:
            st.error(message)
