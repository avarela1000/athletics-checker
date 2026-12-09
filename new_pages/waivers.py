import streamlit as st
from styles import load_css
from database import (
    init_db, get_missing_waivers, get_waiver_list, sign_waiver, get_dashboard_stats
)

st.markdown(load_css(), unsafe_allow_html=True)

# Build project.db if it doesn't exist yet
init_db()

st.title("Waiver Management")
st.caption("DeVries Gym Management System")

st.divider()

_, _, completed, missing = get_dashboard_stats()

col1, col2 = st.columns(2)
col1.metric("Signed Waivers", completed)
col2.metric("Missing Waivers", missing)

st.divider()

# Anti join: people with no waiver row
st.subheader("Missing a Waiver")

missing_df = get_missing_waivers()

if missing_df.empty:
    st.success("Everyone has signed their waiver.")

else:
    st.dataframe(missing_df, width="stretch", hide_index=True)

    choice = st.selectbox(
        "Mark a waiver as signed",
        missing_df["ID Number"],
        format_func=lambda pid: (
            missing_df.loc[missing_df["ID Number"] == pid, "Name"].iloc[0]
            + f" ({pid})"
        )
    )

    if st.button("Mark as Signed", width="stretch"):
        if sign_waiver(choice):     # INSERT INTO waivers
            st.success("Waiver saved.")
            st.rerun()
        else:
            st.error("That person already has a waiver.")

st.divider()

# Everyone's waiver status
st.subheader("All Waivers")

search = st.text_input(
    "Search",
    placeholder="Search by name or ID"
)

waivers = get_waiver_list(search)

st.dataframe(waivers, width="stretch", hide_index=True)
st.caption(f"Showing {len(waivers)} people")
