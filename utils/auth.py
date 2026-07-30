# utils/auth.py
import streamlit as st
import hashlib
import re
from utils.db_factory import get_db
from utils.styles import render_form_style

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9_%+-]+(?:\.[a-zA-Z0-9_%+-]+)*@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def login_page():
    """Render login page"""
    st.markdown(render_form_style(), unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h2 class='form-title'>Login to Your Account</h2>", unsafe_allow_html=True)
        
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input(
                "Email Address",
                placeholder="your@email.com",
                key="login_email",
                label_visibility="collapsed"
            )
            
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password",
                label_visibility="collapsed"
            )
            
            submit_button = st.form_submit_button(
                "🔓 Login",
                use_container_width=True
            )
            
            if submit_button:
                if not email or not password:
                    st.error("❌ Please fill in all fields")
                elif not validate_email(email):
                    st.error("❌ Invalid email format")
                else:
                    db = get_db()
                    user = db.get_user(email)
                    
                    if user:
                        password_hash = hash_password(password)
                        if user['password_hash'] == password_hash:
                            st.session_state.authenticated = True
                            st.session_state.user_email = email
                            st.session_state.user_name = user['full_name']
                            st.session_state.business_name = user['business_name']
                            db.update_user_last_login(email)
                            st.success("✅ Login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Invalid password")
                    else:
                        st.error("❌ User not found. Please register first.")

def register_page():
    """Render registration page"""
    st.markdown(render_form_style(), unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h2 class='form-title'>Create Your Account</h2>", unsafe_allow_html=True)
        
        with st.form("register_form", clear_on_submit=True):
            email = st.text_input(
                "Email Address",
                placeholder="your@email.com",
                key="register_email",
                label_visibility="collapsed"
            )
            
            full_name = st.text_input(
                "Full Name",
                placeholder="John Doe",
                key="register_fullname",
                label_visibility="collapsed"
            )
            
            business_name = st.text_input(
                "Business Name",
                placeholder="Your Company",
                key="register_business",
                label_visibility="collapsed"
            )
            
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Create a strong password",
                key="register_password",
                label_visibility="collapsed"
            )
            
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                placeholder="Re-enter your password",
                key="register_confirm",
                label_visibility="collapsed"
            )
            
            submit_button = st.form_submit_button(
                "✅ Register",
                use_container_width=True
            )
            
            if submit_button:
                # Validation
                if not all([email, full_name, business_name, password, confirm_password]):
                    st.error("❌ Please fill in all fields")
                elif not validate_email(email):
                    st.error("❌ Invalid email format")
                elif len(password) < 6:
                    st.error("❌ Password must be at least 6 characters")
                elif password != confirm_password:
                    st.error("❌ Passwords do not match")
                else:
                    db = get_db()
                    if db.user_exists(email):
                        st.error("❌ Email already registered. Please login instead.")
                    else:
                        password_hash = hash_password(password)
                        if db.add_user(email, full_name, business_name, password_hash):
                            st.success("✅ Registration successful! Please login now.")
                            st.balloons()
                        else:
                            st.error("❌ Registration failed. Please try again.")
