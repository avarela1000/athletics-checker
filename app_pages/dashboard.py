import streamlit as st

st.title("Gym Dashboard")
st.write("Welcome to the gym management system!")

import streamlit as st
import streamlit.components.v1 as components

# Pulls Streamlit's active theme text color (falls back to white if older Streamlit)
try:
    text_color = st.context.theme.get("textColor", "#FAFAFA")
except Exception:
    text_color = "#FAFAFA"

clock_html = f"""
<div id="clock-container" style="font-family: 'Source Sans Pro', sans-serif; color: {text_color};">
    <div id="time" style="font-size: 32px; font-weight: bold; line-height: 1.2;"></div>
    <div id="date" style="font-size: 16px; opacity: 0.8;"></div>
</div>

<script>
function updateClock() {{
    const now = new Date();
    
    // 12-hour time format
    const timeOptions = {{ hour: 'numeric', minute: '2-digit', second: '2-digit', hour12: true }};
    document.getElementById('time').innerText = now.toLocaleTimeString('en-US', timeOptions);
    
    // Date format (e.g., Thursday, December 3, 2026)
    const dateOptions = {{ weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' }};
    document.getElementById('date').innerText = now.toLocaleDateString('en-US', dateOptions);
}}

// Fallback: sync with parent Streamlit app text color if st.context.theme isn't available
try {{
    const parentColor = window.parent.getComputedStyle(window.parent.document.body).color;
    if (parentColor) {{
        document.getElementById('clock-container').style.color = parentColor;
    }}
}} catch (e) {{}}

setInterval(updateClock, 1000);
updateClock();
</script>
"""

components.html(clock_html, height=75)
