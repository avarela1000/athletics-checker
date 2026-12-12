
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
from datetime import datetime
from styles import load_css

# Load styling
st.markdown(load_css(), unsafe_allow_html=True)

# Header
header_col, clock_col = st.columns([3, 1])

with header_col:
    st.title("Equipment Management")
    st.caption("DeVries Gym Management System")

with clock_col:
    clock_html = """
    <div style="font-family: sans-serif; color: #E8EDE9;">
        <div id="time" style="font-size: 28px; font-weight: bold;"></div>
        <div id="date" style="font-size: 13px; opacity: 0.8;"></div>
    </div>

    <script>
    function updateClock() {
        const now = new Date();

        document.getElementById('time').innerText =
            now.toLocaleTimeString('en-US', {
                hour: 'numeric',
                minute: '2-digit',
                second: '2-digit'
            });

        document.getElementById('date').innerText =
            now.toLocaleDateString('en-US', {
                weekday: 'long',
                month: 'long',
                day: 'numeric'
            });
    }

    setInterval(updateClock, 1000);
    updateClock();
    </script>
    """

    components.html(clock_html, height=65)

st.divider()

# Sample equipment inventory
if "equipment" not in st.session_state:
    st.session_state.equipment = [
        {
            "ID": "EQ001",
            "Equipment": "Lacrosse Stick",
            "Category": "Sports Equipment",
            "Quantity": 10,
            "Available": 7
        },
        {
            "ID": "EQ002",
            "Equipment": "Basketball",
            "Category": "Sports Equipment",
            "Quantity": 12,
            "Available": 8
        },
        {
            "ID": "EQ003",
            "Equipment": "Soccer Ball",
            "Category": "Sports Equipment",
            "Quantity": 15,
            "Available": 10
        },
        {
            "ID": "EQ004",
            "Equipment": "Resistance Band",
            "Category": "Fitness Equipment",
            "Quantity": 8,
            "Available": 8
        },
        {
            "ID": "EQ005",
            "Equipment": "Yoga Mat",
            "Category": "Fitness Equipment",
            "Quantity": 20,
            "Available": 15
        }
    ]

if "rentals" not in st.session_state:
    st.session_state.rentals = []

# Overview
st.subheader("Equipment Overview")

total_items = sum(
    item["Quantity"] for item in st.session_state.equipment
)

available_items = sum(
    item["Available"] for item in st.session_state.equipment
)

checked_out = total_items - available_items

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Equipment", total_items)
col2.metric("Available", available_items)
col3.metric("Checked Out", checked_out)
col4.metric("Active Rentals", len(st.session_state.rentals))

st.divider()

# Equipment inventory
st.subheader("Equipment Inventory")

inventory = pd.DataFrame(st.session_state.equipment)

st.dataframe(
    inventory,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Rental actions
rental_tab, return_tab = st.tabs(["Check Out Equipment", "Return Equipment"])

# CHECK OUT
with rental_tab:

    st.subheader("New Equipment Rental")

    equipment_options = [
        item["Equipment"]
        for item in st.session_state.equipment
        if item["Available"] > 0
    ]

    if equipment_options:

        borrower = st.text_input(
            "Student / Staff Name",
            placeholder="Enter borrower's name"
        )

        borrower_id = st.text_input(
            "Student / Staff ID",
            placeholder="Enter ID"
        )

        selected_equipment = st.selectbox(
            "Select Equipment",
            equipment_options
        )

        quantity = st.number_input(
            "Quantity",
            min_value=1,
            value=1,
            step=1
        )

        if st.button("Check Out Equipment", use_container_width=True):

            item = next(
                item for item in st.session_state.equipment
                if item["Equipment"] == selected_equipment
            )

            if not borrower.strip() or not borrower_id.strip():
                st.error("Please enter the borrower's name and ID.")

            elif quantity > item["Available"]:
                st.error("Not enough equipment available.")

            else:
                item["Available"] -= quantity

                st.session_state.rentals.append({
                    "Rental ID": len(st.session_state.rentals) + 1,
                    "Borrower": borrower.strip(),
                    "Borrower ID": borrower_id.strip(),
                    "Equipment": selected_equipment,
                    "Quantity": quantity,
                    "Checkout Time": datetime.now()
                })

                st.success("Equipment checked out successfully!")
                st.rerun()

    else:
        st.info("No equipment is currently available.")

# RETURN
with return_tab:

    st.subheader("Equipment Returns")

    if st.session_state.rentals:

        rental_options = [
            rental["Rental ID"]
            for rental in st.session_state.rentals
        ]

        selected_rental = st.selectbox(
            "Select Rental",
            rental_options
        )

        rental = next(
            rental for rental in st.session_state.rentals
            if rental["Rental ID"] == selected_rental
        )

        st.write("**Borrower:**", rental["Borrower"])
        st.write("**Equipment:**", rental["Equipment"])
        st.write("**Quantity:**", rental["Quantity"])

        if st.button("Complete Return", use_container_width=True):

            item = next(
                item for item in st.session_state.equipment
                if item["Equipment"] == rental["Equipment"]
            )

            item["Available"] += rental["Quantity"]

            st.session_state.rentals.remove(rental)

            st.success("Equipment returned successfully!")
            st.rerun()

    else:
        st.info("There are no active equipment rentals.")

st.divider()

# Active rentals
st.subheader("Currently Checked Out")

if st.session_state.rentals:

    rentals_df = pd.DataFrame(st.session_state.rentals)

    rentals_df["Checkout Time"] = pd.to_datetime(
        rentals_df["Checkout Time"]
    ).dt.strftime("%b %d, %Y - %I:%M %p")

    st.dataframe(
        rentals_df,
        use_container_width=True,
        hide_index=True
    )

else:
    st.success("All equipment has been returned.")

st.divider()

# Attention needed
st.subheader("Attention Needed")

if checked_out > 0:
    st.warning(f"{checked_out} pieces of equipment are currently checked out.")
else:
    st.success("All equipment is available.")
