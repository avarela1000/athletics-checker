def load_css():
    return """
    <style>
    .stApp {
        background-color: #171C22;
        color: #E8EDE9;
    }

    [data-testid="stSidebar"] {
        background-color: #202A30;
        border-right: 1px solid #34443F;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stMetric"] {
        background-color: #25332F;
        border: 1px solid #365247;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .stButton > button {
        background-color: #174B3A;
        color: white;
        border-radius: 8px;
        border: none;
    }

    .stButton > button:hover {
        background-color: #21664D;
        color: white;
    }

    hr {
        border-color: #34443F;
    }
    </style>
    """