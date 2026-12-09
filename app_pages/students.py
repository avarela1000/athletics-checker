import streamlit as st
from styles import load_css
from database import (
    init_db, get_overview, get_people_table, add_person, normalize_id, ROLES
)

# Load website styling
st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

# Page heading
st.title("Gym Roster")
st.caption("DeVries Gym Management System")

st.divider()

# Overview cards (person_summary view)
total_people, inside, missing = get_overview()

st.subheader("Roster Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total People", total_people)
col2.metric("Currently Inside", inside)
col3.metric("Missing Waivers", missing)

st.divider()

# Add new person
st.subheader("Add New Person")

with st.form("add_person_form"):

    person_name = st.text_input(
        "Full Name",
        placeholder="Enter their full name"
    )

    person_id = st.text_input(
        "ID Number",
        placeholder="Enter their ID number"
    )

    role = st.selectbox(
        "Role",
        ROLES
    )

    waiver_signed = st.checkbox(
        "They have signed their waiver"
    )

    submitted = st.form_submit_button(
        "Add Person",
        width="stretch"
    )

    if submitted:

        person_name = " ".join(person_name.split())
        clean_id = normalize_id(person_id)

        if not person_name or not person_id.strip():
            st.error("Please enter both a name and ID.")

        elif clean_id is None:
            st.error("ID number must be numbers only.")

        # INSERT INTO people (and waivers, if checked)
        elif not add_person(clean_id, person_name, role, waiver_signed):
            st.error(f"ID {clean_id} already exists.")

        else:
            st.success(f"{person_name} has been added!")
            st.rerun()

st.divider()

# Directory
st.subheader("Registered People")

search_col, role_col = st.columns([3, 1])

with search_col:
    search = st.text_input(
        "Search",
        placeholder="Search by name or ID"
    )

with role_col:
    role_filter = st.selectbox(
        "Role Filter",
        ["All"] + ROLES
    )

if total_people > 0:

    # SELECT ... FROM person_summary WHERE (name LIKE ? OR person_id LIKE ?) AND role = ?
    filtered_df = get_people_table(search, role_filter)

    # Style table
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
        f"Showing {len(filtered_df)} of {total_people} people"
    )

else:
    st.info("No one has been registered yet.")
