# utils/styles.py
import streamlit as st
import os
import base64

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def render_header():
    """Render top branding header with VE logo and company title"""
    logo_path = os.path.join("assets", "logo.png")
    
    logo_html = ""
    if os.path.exists(logo_path):
        b64_img = get_base64_of_bin_file(logo_path)
        logo_html = f'<img src="data:image/png;base64,{b64_img}" style="height: 65px; width: 65px; border-radius: 50%; border: 2px solid #00E5FF; box-shadow: 0 0 15px rgba(0,229,255,0.4); margin-right: 18px;">'

    st.markdown(
        f"""
        <div class="stellar-header">
            <div style="display: flex; align-items: center;">
                {logo_html}
                <div>
                    <h1 style="color: #FFFFFF; font-size: 26px; margin: 0;">Vishwakarma Enterprises</h1>
                    <p style="color: #38BDF8; font-size: 13px; margin: 2px 0 0 0; font-weight: 500;">
                        Specialist in Wooden Furnitures & Interior Design • Official Billing Portal
                    </p>
                </div>
            </div>
            <div style="text-align: right;">
                <span style="background: rgba(0, 229, 255, 0.1); border: 1px solid #00E5FF; color: #00E5FF; padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: 600;">
                    ⚡ Exclusive Enterprise Edition
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_form_style():
    """Form style helper for backwards compatibility"""
    return ""

def render_button_style():
    """Button style helper for backwards compatibility"""
    return ""
