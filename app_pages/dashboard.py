import streamlit as st

st.title("Gym Dashboard")
st.write("Welcome to then Devries Gym Management System!")

import streamlit as st
import streamlit.components.v1 as components

clock_html = """
<div style="font-family: 'Source Sans Pro', sans-serif; color: #FAFAFA;">
    <div id="time" style="font-size: 32px; font-weight: bold; line-height: 1.2;"></div>
    <div id="date" style="font-size: 16px; opacity: 0.8;"></div>
</div>

<script>
function updateClock() {
    const now = new Date();
    
    const timeOptions = { hour: 'numeric', minute: '2-digit', second: '2-digit', hour12: true };
    document.getElementById('time').innerText = now.toLocaleTimeString('en-US', timeOptions);
    
    const dateOptions = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    document.getElementById('date').innerText = now.toLocaleDateString('en-US', dateOptions);
}

setInterval(updateClock, 1000);
updateClock();
</script>
"""

components.html(clock_html, height=75)
