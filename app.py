
import streamlit as st

st.set_page_config(
    page_title="Gym Management",
    page_icon="🏋️",
    layout="wide"
)

dashboard = st.Page(
    "app_pages/dashboard.py",
    title="Dashboard",
    icon=":material/dashboard:",
    default=True
)

check_in = st.Page(
    "app_pages/check_in.py",
    title="Check In / Out",
    icon=":material/qr_code_scanner:"
)

students = st.Page(
    "app_pages/students.py",
    title="Student Roster",
    icon=":material/groups:"
)

history = st.Page(
    "app_pages/history.py",
    title="Attendance History",
    icon=":material/history:"
)
waivers = st.Page(
    "app_pages/waivers.py",
    title="Waiver Management",
    icon=":material/description:"
)

pg = st.navigation([
    dashboard,
    check_in,
    students,
    history
])

pg = st.navigation([
    dashboard,
    check_in,
    students,
    waivers,
    history
])
pg.run()
