
import streamlit as st
from styles import load_css
from database import init_db, get_overview, get_students_table, add_student

# Load website styling
st.markdown(load_css(), unsafe_allow_html=True)

# Make sure the table exists and the starting students are loaded
init_db()

# Page heading
st.title("Student Roster")
st.caption("DeVries Gym Management System")

st.divider()

# Calculate student information (SELECT COUNT / SUM)
total_students, inside, missing = get_overview()

# Overview cards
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
        placeholder="Enter student ID"
    )

    waiver_signed = st.checkbox(
        "Student has signed their waiver"
    )

    submitted = st.form_submit_button(
        "Add Student",
        use_container_width=True
    )

    if submitted:

        student_name = student_name.strip()
        student_id = student_id.strip()

        if not student_name or not student_id:
            st.error("Please enter both a name and ID.")

        # INSERT into the database
        elif not add_student(student_id, student_name, waiver_signed):
            st.error("This student ID already exists.")

        else:
            st.success(
                f"{student_name} has been added!"
            )

            st.rerun()

st.divider()

# Student directory
st.subheader("Registered Students")

search = st.text_input(
    "Search Students",
    placeholder="Search by name or ID"
)

if total_students > 0:

    # SELECT ... WHERE name LIKE ? OR student_id LIKE ?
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
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_df)} of {total_students} students"
    )

else:
    st.info("No students have been registered yet.")
