
def load_css():
    return """
    <style>
    /* Main background and text */
    .stApp {
        background-color: #171C22;
        color: #FFFFFF;
    }

    /* All general text */
    p, label, span, div {
        color: #FFFFFF;
    }
    /* Black text on light-colored alert boxes */
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #000000 !important;
}

   /* Sidebar */
[data-testid="stSidebar"] {
    background-color: #202A30;
    border-right: 1px solid #34443F;
}

/* Center and enlarge sidebar logo */
[data-testid="stSidebar"] [data-testid="stLogo"] {
    display: flex;
    justify-content: center;
    width: 100%;
    padding: 15px 10px;
}

[data-testid="stSidebar"] [data-testid="stLogo"] img {
    width: 220px !important;
    max-width: 100%;
    object-fit: contain;
    background-color: #FFFFFF;
    border-radius: 12px;
    padding: 8px;
} 

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] a {
        color: #FFFFFF !important;
    }

    /* Headings */
    h1, h2, h3, h4 {
        color: #FFFFFF !important;
    }

    /* Captions */
    .stCaption, [data-testid="stCaptionContainer"] {
        color: #FFFFFF !important;
    }

    /* Page spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #25332F;
        border: 1px solid #365247;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p {
        color: #FFFFFF !important;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
    }

    /* All buttons */
.stButton > button,
.stFormSubmitButton > button {
    background-color: #174B3A !important;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
    width: 100%;
}

/* Button hover */
.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #21664D !important;
    color: #FFFFFF !important;
}

    /* DROPDOWN SELECTED TEXT */
[data-baseweb="select"],
[data-baseweb="select"] * {
    color: #171C22 !important;
    -webkit-text-fill-color: #171C22 !important;
}

/* DROPDOWN MENU */
[data-baseweb="popover"],
[data-baseweb="popover"] *,
[data-baseweb="menu"],
[data-baseweb="menu"] *,
[role="listbox"],
[role="listbox"] *,
[role="option"],
[role="option"] * {
    color: #171C22 !important;
    -webkit-text-fill-color: #171C22 !important;
}

/* DROPDOWN BACKGROUND */
[data-baseweb="popover"],
[data-baseweb="menu"] {
    background-color: #FFFFFF !important;
}

/* DROPDOWN OPTIONS */
[role="option"] {
    background-color: #FFFFFF !important;
}

/* DROPDOWN HOVER */
[role="option"]:hover {
    background-color: #E8EDE9 !important;
}
    /* Dividers */
    hr {
        border-color: #34443F;
    }
    </style>
    """
