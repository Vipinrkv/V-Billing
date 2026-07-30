# utils/dashboard.py
import streamlit as st
import pandas as pd
import json
import uuid
import base64
from datetime import datetime, timedelta
from utils.db_factory import get_db, get_db_mode
from utils.billing import generate_pdf_bill

def dashboard_page():
    """Render main dashboard page for Vishwakarma Enterprises"""
    
    db_mode = get_db_mode()
    
    # Sidebar with company profile
    with st.sidebar:
        st.markdown(
            f"""
            <div style='background: linear-gradient(145deg, rgba(15, 23, 42, 0.9) 0%, rgba(10, 15, 30, 0.95) 100%); 
                        border: 1px solid rgba(56, 189, 248, 0.3); 
                        border-radius: 12px; padding: 18px; margin-bottom: 20px; box-shadow: 0 4px 20px rgba(0,0,0,0.5);'>
                <h4 style='color: #00E5FF; margin: 0 0 10px 0; font-size: 16px;'>🏢 Enterprise Account</h4>
                <p style='color: #FFFFFF; font-weight: 600; margin: 4px 0;'>Vishwakarma Enterprises</p>
                <p style='color: #94A3B8; font-size: 13px; margin: 2px 0;'>Proprietor: Ramkishor Vishwakarma</p>
                <p style='color: #94A3B8; font-size: 13px; margin: 2px 0;'>📞 9096656918 / 9075930480</p>
                <div style='margin-top: 12px; padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.1);'>
                    <span style='color: #38BDF8; font-size: 12px;'>🔌 Database Mode: <b>{db_mode}</b></span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # Dashboard tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview",
        "📝 Create Bill",
        "👁️ Review Bills",
        "🖨️ Download / Print Bill",
        "⚙️ Settings & Database"
    ])
    
    with tab1:
        render_dashboard_overview()
    
    with tab2:
        render_create_bill()
    
    with tab3:
        render_review_bills()
    
    with tab4:
        render_download_bill()
    
    with tab5:
        render_customize_bill()

def render_dashboard_overview():
    """Render dashboard overview with statistics"""
    st.markdown("<h3 style='color: #00E5FF; font-weight: 700; margin-bottom: 16px;'>📊 Dashboard Overview</h3>", unsafe_allow_html=True)
    
    db = get_db()
    bills = db.get_user_bills(st.session_state.user_email)
    
    # Calculate statistics
    total_bills = len(bills)
    total_amount = sum([float(bill.get('Amount', 0)) for bill in bills if bill.get('Amount')])
    active_bills = len([b for b in bills if b.get('Status') == 'Active'])
    
    # Display metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(
            f"""
            <div class='metric-card'>
                <p style='color: #94A3B8; font-size: 13px; margin: 0; font-weight: 500;'>📋 Total Invoices Generated</p>
                <h2 style='color: #FFFFFF; margin: 10px 0 0 0; font-weight: 800; text-shadow: 0 0 12px rgba(0, 229, 255, 0.4);'>{total_bills}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col2:
        st.markdown(
            f"""
            <div class='metric-card'>
                <p style='color: #94A3B8; font-size: 13px; margin: 0; font-weight: 500;'>💰 Total Billed Amount</p>
                <h2 style='color: #00E5FF; margin: 10px 0 0 0; font-weight: 800; text-shadow: 0 0 12px rgba(0, 229, 255, 0.5);'>₹{total_amount:,.2f}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col3:
        st.markdown(
            f"""
            <div class='metric-card'>
                <p style='color: #94A3B8; font-size: 13px; margin: 0; font-weight: 500;'>🔵 Active / Pending Invoices</p>
                <h2 style='color: #38BDF8; margin: 10px 0 0 0; font-weight: 800; text-shadow: 0 0 12px rgba(56, 189, 248, 0.4);'>{active_bills}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    st.markdown("<br/>", unsafe_allow_html=True)
    
    # Recent bills
    st.markdown("<h4 style='color: #FFFFFF; font-weight: 600;'>📋 Recent Bills</h4>", unsafe_allow_html=True)
    
    if bills:
        df = pd.DataFrame(bills)
        display_cols = ['Bill Number', 'Client Name', 'Amount', 'Created Date', 'Status']
        
        # Ensure display columns exist
        for col in display_cols:
            if col not in df.columns:
                df[col] = ""
                
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
        df["Amount"] = df["Amount"].apply(lambda x: f"₹{x:,.2f}" if pd.notnull(x) else "₹0.00")
        
        st.dataframe(
            df[display_cols].head(10),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Bill Number": st.column_config.TextColumn(width="medium"),
                "Client Name": st.column_config.TextColumn(width="medium"),
                "Amount": st.column_config.TextColumn(width="medium"),
                "Created Date": st.column_config.TextColumn(width="medium"),
                "Status": st.column_config.TextColumn(width="small")
            }
        )
    else:
        st.info("📭 No bills created yet. Create your first bill using the 'Create Bill' tab.")

def render_create_bill():
    """Render create bill form formatted for Vishwakarma Enterprises layout"""
    st.markdown("<h3 style='color: #00E5FF; font-weight: 700;'>📝 Create New Invoice</h3>", unsafe_allow_html=True)
    
    db = get_db()
    with st.form("create_bill_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            bill_number = st.text_input(
                "Bill Number",
                placeholder="INV-001",
                value=f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            )
            
            client_name = st.text_input(
                "Customer's Name",
                placeholder="e.g. Sumit / Ramesh Dhonde"
            )
        
        with col2:
            client_email = st.text_input(
                "Contact No.",
                placeholder="e.g. 9004983789 / 9922448984"
            )
            
            bill_date = st.date_input(
                "Bill Date",
                value=datetime.now()
            )

        description = st.text_area(
            "Notes / Special Instructions (Optional)",
            placeholder="Additional notes or payment terms",
            height=60
        )
        
        # Bill items
        st.markdown("---")
        st.markdown("<h4 style='color: #38BDF8;'>📦 Invoice Line Items</h4>", unsafe_allow_html=True)
        st.caption("Organize items under categories (e.g., Kitchen, Bedroom 1, Bedroom 2, Other). Remarks can be dimensions (e.g. 10.5 X 1.5 X 2no. =31.5sqft) or custom description.")
        
        num_items = st.number_input(
            "Number of Items",
            min_value=1,
            max_value=30,
            value=st.session_state.get("num_items", 5),
            key="num_items"
        )
        
        items = []
        
        # Table Header
        h_cols = st.columns([1.5, 2.5, 3, 1.5])
        h_cols[0].markdown("<small style='color: #38BDF8;'><b>Category</b></small>", unsafe_allow_html=True)
        h_cols[1].markdown("<small style='color: #38BDF8;'><b>Description</b></small>", unsafe_allow_html=True)
        h_cols[2].markdown("<small style='color: #38BDF8;'><b>Remark / Measurements</b></small>", unsafe_allow_html=True)
        h_cols[3].markdown("<small style='color: #38BDF8;'><b>Price (₹)</b></small>", unsafe_allow_html=True)

        for i in range(num_items):
            cols = st.columns([1.5, 2.5, 3, 1.5])
            
            default_cat = "Kitchen" if i < 3 else ("Bedroom 1" if i < 6 else "Other")

            category = cols[0].text_input(
                f"Cat {i}",
                value=default_cat,
                key=f"cat_{i}",
                label_visibility="collapsed",
                placeholder="Category"
            )

            desc = cols[1].text_input(
                f"Desc {i}",
                key=f"desc_{i}",
                label_visibility="collapsed",
                placeholder="Item name (e.g. Loft, Bed)"
            )

            remark = cols[2].text_input(
                f"Remark {i}",
                key=f"remark_{i}",
                label_visibility="collapsed",
                placeholder="Dimensions (e.g. 10.5 X 1.5 X 2no. =31.5sqft)"
            )

            price = cols[3].number_input(
                f"Price {i}",
                value=0.0,
                min_value=0.0,
                step=100.0,
                key=f"price_{i}",
                label_visibility="collapsed"
            )

            if desc or price > 0:
                items.append({
                    "category": category.strip(),
                    "description": desc.strip(),
                    "remark": remark.strip(),
                    "price": price,
                    "amount": price
                })

        total_amount = sum(item["amount"] for item in items)
        st.markdown("---")
        st.markdown("<h4 style='color: #00E5FF;'>💰 Total Amount</h4>", unsafe_allow_html=True)
        st.metric(label="Total (In INR)", value=f"₹{total_amount:,.2f}")
        
        submit_button = st.form_submit_button(
            "💾 Save & Produce Bill",
            use_container_width=True
        )
        
        if submit_button:
            if not client_name or total_amount <= 0 or not items:
                st.error("❌ Please enter Customer Name and at least one item with a description and price.")
            else:
                if not bill_number:
                    bill_number = f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    
                bill_id = str(uuid.uuid4())
                items_json = json.dumps(items)
                due_date_str = (bill_date + timedelta(days=30)).strftime("%d-%m-%Y")
                
                success = db.add_bill(
                    bill_id, 
                    st.session_state.user_email,
                    bill_number, 
                    client_name, 
                    client_email,
                    total_amount,
                    description,
                    due_date_str,
                    items_json
                )
                
                if success:
                    st.success("✅ Bill created successfully!")
                    st.balloons()
                    st.cache_data.clear()
                else:
                    st.error("❌ Failed to save bill to database.")

def render_review_bills():
    """Render bill review page"""
    st.markdown("<h3 style='color: #00E5FF; font-weight: 700;'>👁️ Review Bills</h3>", unsafe_allow_html=True)
    
    db = get_db()
    bills = db.get_user_bills(st.session_state.user_email)
    
    if bills:
        df = pd.DataFrame(bills)
        
        col1, col2 = st.columns(2)
        
        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All", "Active", "Paid", "Overdue"],
                key="status_filter"
            )
        
        with col2:
            search_term = st.text_input("Search by Bill Number or Customer Name", "", placeholder="Search...")
        
        if status_filter != "All" and "Status" in df.columns:
            df = df[df['Status'] == status_filter]
        
        if search_term:
            mask = pd.Series([False] * len(df))
            if "Bill Number" in df.columns:
                mask |= df['Bill Number'].astype(str).str.contains(search_term, case=False, na=False)
            if "Client Name" in df.columns:
                mask |= df['Client Name'].astype(str).str.contains(search_term, case=False, na=False)
            df = df[mask]
        
        if not df.empty:
            for idx, row in df.iterrows():
                b_num = row.get('Bill Number', 'N/A')
                c_name = row.get('Client Name', 'N/A')
                amt_val = float(row.get('Amount', 0)) if row.get('Amount') else 0.0
                
                with st.expander(f"📄 {b_num} - {c_name} - ₹{amt_val:,.2f}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Customer Name:** {c_name}")
                        st.write(f"**Contact No.:** {row.get('Client Email', row.get('Client Contact/Email', ''))}")
                        st.write(f"**Created Date:** {str(row.get('Created Date', ''))[:10]}")
                    
                    with col2:
                        st.write(f"**Status:** {row.get('Status', 'Active')}")
                        st.write(f"**Total Amount:** ₹{amt_val:,.2f}")
                        if row.get('Description'):
                            st.write(f"**Notes:** {row['Description']}")
                    
                    if row.get('Items JSON'):
                        try:
                            items = json.loads(row['Items JSON'])
                            st.markdown("**Bill Line Items:**")
                            items_df = pd.DataFrame(items)
                            st.dataframe(items_df, use_container_width=True, hide_index=True)
                        except Exception:
                            st.write(f"Items: {row['Items JSON']}")
        else:
            st.info("📭 No bills found matching your criteria.")
    else:
        st.info("📭 No bills created yet. Create your first bill using the 'Create Bill' tab.")

def render_download_bill():
    """Render download and print bill page with live PDF preview"""
    st.markdown("<h3 style='color: #00E5FF; font-weight: 700;'>🖨️ Print or Download Bill</h3>", unsafe_allow_html=True)
    
    db = get_db()
    bills = db.get_user_bills(st.session_state.user_email)
    
    if bills:
        bill_options = []
        for bill in bills:
            b_num = bill.get('Bill Number', 'INV-000')
            c_name = bill.get('Client Name', 'Customer')
            amt_val = float(bill.get('Amount', 0)) if bill.get('Amount') else 0.0
            bill_options.append(f"{b_num} - {c_name} (₹{amt_val:,.2f})")
            
        selected_bill_option = st.selectbox(
            "Select an invoice to print or download",
            bill_options,
            key="download_bill_select"
        )
        
        if selected_bill_option:
            bill_idx = bill_options.index(selected_bill_option)
            bill = bills[bill_idx]
            
            st.markdown("---")
            
            # Generate PDF
            try:
                business_name = "Vishwakarma Enterprises"
                pdf_buffer = generate_pdf_bill(
                    bill, 
                    business_name=business_name, 
                    user_email=st.session_state.user_email,
                    style_config=st.session_state.get("bill_style", {})
                )
                
                pdf_bytes = pdf_buffer.getvalue()
                base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
                
                col1, col2 = st.columns([1, 1])
                
                with col1:
                    st.download_button(
                        label="📥 Download Bill PDF",
                        data=pdf_bytes,
                        file_name=f"{bill.get('Bill Number', 'INV')}_{bill.get('Client Name', 'Bill')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                
                with col2:
                    st.markdown("""
                        <p style='text-align: center; color: #38BDF8; margin-top: 8px;'>
                            💡 <i>Use the print button inside the viewer below to print directly!</i>
                        </p>
                    """, unsafe_allow_html=True)

                st.markdown("### 📄 Live Bill PDF Preview")
                pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="750px" type="application/pdf" style="border: 2px solid #00E5FF; border-radius: 12px; box-shadow: 0 0 25px rgba(0,229,255,0.3);"></iframe>'
                st.markdown(pdf_display, unsafe_allow_html=True)
                
            except Exception as e:
                st.error(f"❌ Error generating PDF bill: {str(e)}")
                import traceback
                st.code(traceback.format_exc())
    else:
        st.info("📭 No bills available to print or download.")

def render_customize_bill():
    """Customize bill header details and database management"""
    st.markdown("<h3 style='color: #00E5FF; font-weight: 700;'>⚙️ Settings & Database Management</h3>", unsafe_allow_html=True)

    if "bill_style" not in st.session_state:
        st.session_state.bill_style = {
            "top_mantra": "|| Shree Ganeshay Namaha ||",
            "proprietor": "Ramkishor\nVishwakarma",
            "contacts": "9096656918\n9075930480",
            "tagline1": "Specialist in : Wooden Furnitures",
            "tagline2": "All Types of Beds & TV ShowCase & Wardrobe & Wooden Doors & Office Table & ETC.",
            "address": "Sr. No. 48/13/3, Shrinagar, Opp. Sajangad Transformer, Rahatani Road, Rahatani, Pune - 411017"
        }

    config = st.session_state.bill_style

    with st.form("customize_form"):
        st.markdown("#### 🧾 Official Header Configuration")
        
        config["top_mantra"] = st.text_input("Top Header Text / Mantra", config.get("top_mantra", "|| Shree Ganeshay Namaha ||"))
        config["proprietor"] = st.text_area("Proprietor Name(s)", config.get("proprietor", "Ramkishor\nVishwakarma"), height=60)
        config["contacts"] = st.text_area("Contact Numbers", config.get("contacts", "9096656918\n9075930480"), height=60)
        config["tagline1"] = st.text_input("Tagline 1", config.get("tagline1", "Specialist in : Wooden Furnitures"))
        config["tagline2"] = st.text_input("Tagline 2", config.get("tagline2", "All Types of Beds & TV ShowCase & Wardrobe & Wooden Doors & Office Table & ETC."))
        config["address"] = st.text_input("Business Address", config.get("address", "Sr. No. 48/13/3, Shrinagar, Opp. Sajangad Transformer, Rahatani Road, Rahatani, Pune - 411017"))

        save_btn = st.form_submit_button("💾 Save Header Configuration", use_container_width=True)
        if save_btn:
            st.session_state.bill_style = config
            st.success("✅ Header configuration updated!")

    st.markdown("---")
    st.markdown("#### 🛠️ Database Repair & Sheets Re-Sync")
    st.caption("Click below to verify database tables, repair missing headers, and re-sync sheets.")
    
    if st.button("⚡ Verify & Repair Database Tables", use_container_width=True):
        try:
            db = get_db()
            if hasattr(db, "recreate_tables"):
                db.recreate_tables()
            st.cache_data.clear()
            st.success("✅ Database tables and sheet headers verified successfully!")
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error repairing database: {e}")