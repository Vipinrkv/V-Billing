# app.py
import streamlit as st
import os
import base64
from pathlib import Path

# Configure page
st.set_page_config(
    page_title="Vishwakarma Enterprises - Billing Portal",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Stellar Theme (Black, White, and Blue shades)
def apply_stellar_theme():
    stellar_css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
        
        :root {
            --bg-dark: #030712;
            --bg-card: rgba(15, 23, 42, 0.85);
            --border-blue: rgba(56, 189, 248, 0.3);
            --border-glow: rgba(0, 229, 255, 0.6);
            --primary-blue: #0066FF;
            --cyan-glow: #00E5FF;
            --text-light: #F8FAFC;
            --text-muted: #94A3B8;
        }

        * {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        /* App container background */
        .stApp {
            background: radial-gradient(circle at 50% 0%, #0C1E3E 0%, #030712 65%, #02040A 100%) !important;
            color: var(--text-light) !important;
        }

        /* Main Header Box */
        .stellar-header {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.9) 0%, rgba(30, 58, 138, 0.4) 100%);
            border: 1px solid var(--border-blue);
            box-shadow: 0 0 30px rgba(0, 102, 255, 0.25);
            border-radius: 16px;
            padding: 24px 32px;
            margin-bottom: 24px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            backdrop-filter: blur(12px);
        }

        .stellar-header h1 {
            color: #FFFFFF !important;
            font-weight: 800 !important;
            letter-spacing: -0.5px;
            margin: 0 !important;
            text-shadow: 0 0 20px rgba(0, 229, 255, 0.5);
        }

        .stellar-header p {
            color: #38BDF8 !important;
            font-size: 14px;
            margin: 4px 0 0 0 !important;
            font-weight: 500;
        }

        /* Custom Cards */
        .metric-card {
            background: linear-gradient(145deg, rgba(15, 23, 42, 0.9) 0%, rgba(10, 15, 30, 0.95) 100%);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 14px;
            padding: 22px;
            margin: 8px 0;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }

        .metric-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 12px 30px rgba(0, 229, 255, 0.25);
            border-color: var(--cyan-glow);
        }

        /* Buttons */
        .stButton > button {
            background: linear-gradient(135deg, #0052CC 0%, #00D4FF 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid #38BDF8 !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            padding: 10px 24px !important;
            box-shadow: 0 0 18px rgba(0, 102, 255, 0.4) !important;
            transition: all 0.3s ease !important;
        }

        .stButton > button:hover {
            background: linear-gradient(135deg, #0066FF 0%, #00E5FF 100%) !important;
            box-shadow: 0 0 28px rgba(0, 229, 255, 0.8) !important;
            transform: translateY(-2px);
            color: #FFFFFF !important;
        }

        /* Input fields */
        .stTextInput > div > div > input,
        .stSelectbox > div > div > select,
        .stNumberInput > div > div > input,
        .stTextArea > div > div > textarea {
            background-color: #0F172A !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(56, 189, 248, 0.4) !important;
            border-radius: 8px !important;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.5) !important;
        }

        .stTextInput > div > div > input:focus,
        .stSelectbox > div > div > select:focus,
        .stNumberInput > div > div > input:focus,
        .stTextArea > div > div > textarea:focus {
            border: 1px solid #00E5FF !important;
            box-shadow: 0 0 16px rgba(0, 229, 255, 0.5) !important;
        }

        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 1px solid rgba(56, 189, 248, 0.2);
            padding-bottom: 6px;
        }

        .stTabs [data-baseweb="tab-list"] button {
            background: rgba(15, 23, 42, 0.6) !important;
            border: 1px solid rgba(56, 189, 248, 0.2) !important;
            color: #94A3B8 !important;
            border-radius: 8px !important;
            padding: 8px 20px !important;
            font-weight: 600 !important;
            transition: all 0.3s ease !important;
        }

        .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
            background: linear-gradient(135deg, #0044B3 0%, #0088FF 100%) !important;
            color: #FFFFFF !important;
            border-color: #00E5FF !important;
            box-shadow: 0 0 20px rgba(0, 229, 255, 0.4) !important;
        }

        /* Dataframe styling */
        .stDataFrame {
            border: 1px solid rgba(56, 189, 248, 0.3) !important;
            border-radius: 10px !important;
            overflow: hidden;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #060D1B !important;
            border-right: 1px solid rgba(56, 189, 248, 0.2) !important;
        }

        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #030712;
        }
        ::-webkit-scrollbar-thumb {
            background: #1E293B;
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #00E5FF;
        }
    </style>
    """
    st.markdown(stellar_css, unsafe_allow_html=True)

apply_stellar_theme()

# Set session state exclusively for Vishwakarma Enterprises
st.session_state.authenticated = True
st.session_state.user_email = "info@vishwakarmaenterprises.com"
st.session_state.user_name = "Ramkishor Vishwakarma"
st.session_state.business_name = "Vishwakarma Enterprises"

# Import dashboard module
from utils.dashboard import dashboard_page
from utils.styles import render_header

def main():
    from utils.db_factory import get_db
    get_db()
    
    # Render top brand header
    render_header()
    
    # Directly render the dashboard
    dashboard_page()

if __name__ == "__main__":
    main()
