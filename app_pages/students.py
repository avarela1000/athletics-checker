
import streamlit as st
import pandas as pd
from styles import load_css

# Load website styling
st.markdown(load_css(), unsafe_allow_html=True)

# Initialize shared student information
if "students" not in st.session_state:
    st.session_state.students = {
        "001234": {
            "name": "Alex Smith",
            "waiver": True,
            "inside": False
        },
        "001235": {
            "name": "Jordan Lee",
            "waiver": False,
            "inside": False
        }
    }

students = st.session_state.students

# Page heading
st.title("Student Roster")
st.caption("DeVries Gym Management System")

st.divider()

# Calculate student information
total_students = len(students)

inside = sum(
    student["inside"] for student in students.values()
)

missing = sum(
    not student["waiver"] for student in students.values()
)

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

        elif student_id in students:
            st.error("This student ID already exists.")

        else:
            students[student_id] = {
                "name": student_name,
                "waiver": waiver_signed,
                "inside": False
            }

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

# Build student table
records = []

for student_id, student in students.items():

    records.append({
        "Student Name": student["name"],
        "Student ID": student_id,
        "Waiver Status": (
            "Signed" if student["waiver"] else "Missing"
        ),
        "Attendance": (
            "Inside" if student["inside"] else "Checked Out"
        )
    })

df = pd.DataFrame(records)


# Search students
if not df.empty:

    filtered_df = df[
        df["Student Name"].str.contains(
            search, case=False, na=False
        ) |
        df["Student ID"].str.contains(
            search, case=False, na=False
        )
    ]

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
