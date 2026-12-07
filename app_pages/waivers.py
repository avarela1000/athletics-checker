
import streamlit as st
import pandas as pd
from styles import load_css

# Load website styling
st.markdown(load_css(), unsafe_allow_html=True)

# Initialize shared student data if needed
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
st.title("Waiver Management")
st.caption("DeVries Gym Management System")

st.divider()

# Calculate waiver totals
total_students = len(students)

signed = sum(
    student["waiver"] for student in students.values()
)

missing = total_students - signed

# Overview cards
st.subheader("Waiver Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Students", total_students)
col2.metric("Signed Waivers", signed)
col3.metric("Missing Waivers", missing)

st.divider()

# Search and filters
st.subheader("Student Waiver Records")

col1, col2 = st.columns(2)

with col1:
    search = st.text_input(
        "Search Students",
        placeholder="Enter student name or ID"
    )

with col2:
    filter_status = st.selectbox(
        "Waiver Status",
        ["All", "Signed", "Missing"]
    )

# Display student records
for student_id, student in students.items():

    name = student["name"]
    status = "Signed" if student["waiver"] else "Missing"

    # Search filter
    if search.lower() not in name.lower() and search not in student_id:
        continue

    # Status filter
    if filter_status != "All" and filter_status != status:
        continue

    st.divider()

    col1, col2, col3 = st.columns([2, 1, 2])

    with col1:
        st.write("**Student Name**")
        st.write(name)

    with col2:
        st.write("**Student ID**")
        st.write(student_id)

    with col3:
        st.write("**Waiver Status**")

        new_status = st.selectbox(
            "Status",
            ["Signed", "Missing"],
            index=0 if student["waiver"] else 1,
            key=f"waiver_{student_id}",
            label_visibility="collapsed"
        )

        # Update shared student information
        student["waiver"] = (new_status == "Signed")

st.divider()

st.caption(f"Showing {total_students} registered students.")
