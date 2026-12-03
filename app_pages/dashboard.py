import streamlit as st

st.title("Gym Dashboard")
st.write("Welcome to the gym management system!")

import time
from datetime import datetime
import streamlit as st

clock_placeholder = st.empty()

while True:
    now = datetime.now().strftime("%I:%M:%S %p")
    clock_placeholder.metric("Current Time", now)
    time.sleep(1)
