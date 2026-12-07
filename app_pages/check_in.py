
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
from datetime import datetime
from styles import load_css

st.markdown(load_css(), unsafe_allow_html=True)

st.title("Check In / Out")
st.caption("DeVries Gym Management System")

# Shared student data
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

if "visitors" not in st.session_state:
    st.session_state.visitors = []

if "attendance" not in st.session_state:
    st.session_state.attendance = []

st.divider()

# Access type
student_tab, guest_tab = st.tabs(["Student Access", "Guest Access"])

# STUDENT ACCESS
with student_tab:

    st.subheader("Student Lookup")
    st.write("Scan a student ID barcode or enter the ID manually.")

    student_id = st.text_input(
        "Student ID / Barcode",
        placeholder="Scan or enter student ID",
        key="student_lookup"
    )

    if student_id:
        student = students.get(student_id.strip())

        if student:
            st.divider()
            st.subheader(student["name"])

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Student ID:**", student_id)
                st.write(
                    "**Attendance:**",
                    "Currently Inside" if student["inside"] else "Checked Out"
                )

            with col2:
                if student["waiver"]:
                    st.success("Waiver Signed")
                else:
                    st.error("Missing Waiver")

            st.divider()

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Check In", use_container_width=True):
                    if not student["waiver"]:
                        st.error("A signed waiver is required.")
                    elif student["inside"]:
                        st.warning("Student is already checked in.")
                    else:
                        student["inside"] = True

                        st.session_state.attendance.append({
                            "Name": student["name"],
                            "Type": "Student",
                            "Action": "Check In",
                            "ID": student_id,
                            "Time": datetime.now()
                        })

                        st.success("Student checked in!")

            with col2:
                if st.button("Check Out", use_container_width=True):
                    if student["inside"]:
                        student["inside"] = False

                        st.session_state.attendance.append({
                            "Name": student["name"],
                            "Type": "Student",
                            "Action": "Check Out",
                            "ID": student_id,
                            "Time": datetime.now()
                        })

                        st.success("Student checked out!")
                    else:
                        st.warning("Student is not currently checked in.")

        else:
            st.error("Student not found.")

# GUEST ACCESS
with guest_tab:

    st.subheader("Guest Registration")
    st.write("Register a visitor before allowing facility access.")

    guest_name = st.text_input(
        "Full Name",
        placeholder="Enter guest name",
        key="guest_name"
    )

    guest_type = st.selectbox(
        "Guest Type",
        ["Community Member", "Visitor", "Other"]
    )

    guest_waiver = st.checkbox(
        "Guest has completed the required waiver"
    )

    if st.button("Register Guest", use_container_width=True):

        if not guest_name.strip():
            st.error("Please enter a guest name.")

        elif not guest_waiver:
            st.error("A signed waiver is required.")

        else:
            guest_id = len(st.session_state.visitors) + 1

            st.session_state.visitors.append({
                "ID": guest_id,
                "Name": guest_name.strip(),
                "Type": guest_type,
                "Inside": False
            })

            st.success(f"{guest_name} has been registered!")

    # Registered guests
    if st.session_state.visitors:

        st.divider()
        st.subheader("Registered Guests")

        for guest in st.session_state.visitors:

            st.write(f"**{guest['Name']}** — {guest['Type']}")

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Check In",
                    key=f"guest_in_{guest['ID']}",
                    use_container_width=True
                ):
                    if guest["Inside"]:
                        st.warning("Guest is already checked in.")
                    else:
                        guest["Inside"] = True

                        st.session_state.attendance.append({
                            "Name": guest["Name"],
                            "Type": "Guest",
                            "Action": "Check In",
                            "ID": guest["ID"],
                            "Time": datetime.now()
                        })

                        st.success("Guest checked in!")

            with col2:
                if st.button(
                    "Check Out",
                    key=f"guest_out_{guest['ID']}",
                    use_container_width=True
                ):
                    if guest["Inside"]:
                        guest["Inside"] = False

                        st.session_state.attendance.append({
                            "Name": guest["Name"],
                            "Type": "Guest",
                            "Action": "Check Out",
                            "ID": guest["ID"],
                            "Time": datetime.now()
                        })

                        st.success("Guest checked out!")
                    else:
                        st.warning("Guest is not currently checked in.")
 