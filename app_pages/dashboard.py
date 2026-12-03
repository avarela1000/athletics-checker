import streamlit as st

st.title("Gym Dashboard")
st.write("Welcome to the gym management system!")

import streamlit as st
import streamlit.components.v1 as components

clock_html = """
<div id="clock" style="font-family: sans-serif; font-size: 32px; font-weight: bold;"></div>
<script>
function updateClock() {
    const now = new Date();
    document.getElementById('clock').innerText = now.toLocaleTimeString();
}
setInterval(updateClock, 1000);
updateClock();
</script>
"""

components.html(clock_html, height=50)