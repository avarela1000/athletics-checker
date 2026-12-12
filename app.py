
import streamlit as st

st.set_page_config(
    page_title="Gym Management",
    page_icon="🏋️",
    layout="wide"
)

st.logo(
    "app_pages/assets/wwcowllogo.jpg",
    size="large"
)
# Dashboard
dashboard = st.Page(
    "app_pages/dashboard.py",
    title="Dashboard",
    icon=":material/dashboard:",
    default=True
)

# Check In / Out
check_in = st.Page(
    "app_pages/check_in.py",
    title="Check In / Out",
    icon=":material/qr_code_scanner:"
)

# Student Roster
students = st.Page(
    "app_pages/students.py",
    title="Student Roster",
    icon=":material/groups:"
)

# Attendance History
history = st.Page(
    "app_pages/history.py",
    title="Attendance History",
    icon=":material/history:"
)

# Waiver Management
waivers = st.Page(
    "app_pages/waivers.py",
    title="Waiver Management",
    icon=":material/description:"
)

equipment = st.Page(
    "app_pages/equipment.py",
    title="Equipment Rentals",
    icon=":material/inventory_2:"
)

# Website navigation
pg = st.navigation([
    dashboard,
    check_in,
    students,
    waivers,
    history,
    equipment
])

pg.run()
