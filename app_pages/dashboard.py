import streamlit as st

st.title("Gym Dashboard")
st.write("Welcome to the gym management system!")

import streamlit as st
import streamlit.components.v1 as components

clock_html = """
<style>
  #clock {
    font-family: "Source Sans Pro", sans-serif;
    font-size: 32px;
    font-weight: bold;
    color: #31333F; /* Dark gray for light mode */
  }
  @media (prefers-color-scheme: dark) {
    #clock {
      color: #FAFAFA; /* Off-white for dark mode */
    }
  }
</style>

<div id="clock"></div>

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
