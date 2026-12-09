import streamlit as st
from styles import load_css
from database import (
    init_db, get_overview, get_students_table, add_student, normalize_id
)

# Load website styling
st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

# Page heading
st.title("Student Roster")
st.caption("DeVries Gym Management System")

st.divider()

# Overview cards (student_summary view)
total_students, inside, missing = get_overview()

st.subheader("Student Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Students", total_students)
col2.metric("Currently Inside", inside)
col3.metric("Missing Waivers", missing)

st.divider()

# Add new student
st.subheader("Add New Student")

with st.form("add_student_form"):

    student_name = st.text_input(
        "Student Full Name",
        placeholder="Enter student's name"
    )

    student_id = st.text_input(
        "Student ID Number",
        placeholder="Enter student ID (up to 6 digits)"
    )

    class_year = st.selectbox(
        "Class Year",
        ["Not sure", 2027, 2028, 2029, 2030]
    )

    waiver_signed = st.checkbox(
        "Student has signed their waiver"
    )

    submitted = st.form_submit_button(
        "Add Student",
        width="stretch"
    )

    if submitted:

        student_name = " ".join(student_name.split())
        clean_id = normalize_id(student_id)
        year = None if class_year == "Not sure" else class_year

        if not student_name or not student_id.strip():
            st.error("Please enter both a name and ID.")

        elif clean_id is None:
            st.error("Student ID must be numbers only, up to 6 digits.")

        # INSERT INTO students (and waivers, if checked)
        elif not add_student(clean_id, student_name, waiver_signed, year):
            st.error(f"Student ID {clean_id} already exists.")

        else:
            st.success(f"{student_name} has been added!")
            st.rerun()

st.divider()

# Student directory
st.subheader("Registered Students")

search = st.text_input(
    "Search Students",
    placeholder="Search by name or ID"
)

if total_students > 0:

    # SELECT ... FROM student_summary WHERE name LIKE ? OR student_id LIKE ?
    filtered_df = get_students_table(search)

    # Style student table
    styled_df = filtered_df.style.set_properties(
        **{
            "background-color": "#25332F",
            "color": "#FFFFFF",
            "border-color": "#365247"
        }
    ).set_table_styles([
        {
            "selector": "th",
            "props": [
                ("background-color", "#174B3A"),
                ("color", "white"),
                ("border-color", "#365247")
            ]
        }
    ])

    st.dataframe(
        styled_df,
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_df)} of {total_students} students"
    )

else:
    st.info("No students have been registered yet.")
