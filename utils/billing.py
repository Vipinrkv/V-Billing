# utils/billing.py
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
from datetime import datetime
import json
import os
import base64
from utils.local_db import LocalDB

# Register Unicode fonts
font_dejavu = os.path.join("fonts", "DejaVuSans.ttf")
font_dejavu_bold = os.path.join("fonts", "DejaVuSans-Bold.ttf")
if os.path.exists(font_dejavu):
    pdfmetrics.registerFont(TTFont("DejaVu", font_dejavu))
if os.path.exists(font_dejavu_bold):
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", font_dejavu_bold))

def get_font_name(bold=False):
    if bold and os.path.exists(font_dejavu_bold):
        return 'DejaVu-Bold'
    elif os.path.exists(font_dejavu):
        return 'DejaVu'
    return 'Helvetica-Bold' if bold else 'Helvetica'

def generate_pdf_bill(bill, business_name=None, user_email=None, column_config=None, style_config=None):
    """
    Generate professional PDF bill matching the Vishwakarma Enterprises format.
    Includes logo, header box, customer info box, grouped item tables, totals and signature block.
    """
    buffer = BytesIO()
    
    # Page setup
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=0.35 * inch,
        rightMargin=0.35 * inch,
        topMargin=0.35 * inch,
        bottomMargin=0.35 * inch
    )
    elements = []
    styles = getSampleStyleSheet()

    # Load style config from LocalDB if not provided
    if not style_config:
        style_config = LocalDB().get_settings()

    # Business & Header defaults
    if not business_name or business_name.strip() == "":
        business_name = "Vishwakarma Enterprises"
        
    proprietor = style_config.get("proprietor", "Ramkishor\nVishwakarma")
    contact_nos = style_config.get("contacts", "9096656918\n9075930480")
    tagline1 = style_config.get("tagline1", "Specialist in : Wooden Furnitures")
    tagline2 = style_config.get("tagline2", "All Types of Beds & TV ShowCase & Wardrobe & Wooden Doors & Office Table & ETC.")
    address = style_config.get("address", "Sr. No. 48/13/3, Shrinagar, Opp. Sajangad Transformer, Rahatani Road, Rahatani, Pune - 411017")
    top_mantra = style_config.get("top_mantra", "|| Shree Ganeshay Namaha ||")

    font_regular = get_font_name(bold=False)
    font_bold = get_font_name(bold=True)

    # Paragraph Styles
    p_top = ParagraphStyle('PTop', parent=styles['Normal'], fontName=font_bold, fontSize=9, alignment=1)
    p_title = ParagraphStyle('PTitle', parent=styles['Normal'], fontName=font_bold, fontSize=18, leading=20, alignment=1)
    p_sub1 = ParagraphStyle('PSub1', parent=styles['Normal'], fontName=font_bold, fontSize=9, leading=11, alignment=1)
    p_sub2 = ParagraphStyle('PSub2', parent=styles['Normal'], fontName=font_bold, fontSize=8, leading=10, alignment=1)
    p_sub3 = ParagraphStyle('PSub3', parent=styles['Normal'], fontName=font_regular, fontSize=7.5, leading=9, alignment=1)

    # 1. Header Logo
    logo_elem = None
    logo_val = style_config.get("logo_url", "")
    if logo_val and logo_val.startswith("data:image/"):
        try:
            header, encoded = logo_val.split(",", 1)
            img_data = base64.b64decode(encoded)
            logo_elem = RLImage(BytesIO(img_data), width=1.1 * inch, height=1.1 * inch)
        except Exception as e:
            logo_elem = None
    elif logo_val and os.path.exists(logo_val):
        try:
            logo_elem = RLImage(logo_val, width=1.1 * inch, height=1.1 * inch)
        except Exception as e:
            logo_elem = None

    if not logo_elem:
        logo_path = os.path.join("assets", "logo.png")
        if os.path.exists(logo_path):
            logo_elem = RLImage(logo_path, width=1.1 * inch, height=1.1 * inch)
        else:
            logo_elem = Paragraph("<b>VE</b>", p_title)

    # 2. Header Center Text
    mid_p = [
        Paragraph(top_mantra, p_top),
        Spacer(1, 2),
        Paragraph(business_name, p_title),
        Spacer(1, 2),
        Paragraph(tagline1, p_sub1),
        Spacer(1, 1),
        Paragraph(tagline2, p_sub2),
        Spacer(1, 1),
        Paragraph(address, p_sub3)
    ]

    # 3. Header Right Contact Box
    proprietor_fmt = proprietor.replace("\n", "<br/>")
    contact_fmt = contact_nos.replace("\n", "<br/>")
    
    right_p = [
        Paragraph(f"<b>{proprietor_fmt}</b>", ParagraphStyle('R1', parent=styles['Normal'], fontName=font_bold, fontSize=10, leading=12, alignment=1)),
        Spacer(1, 4),
        Paragraph(f"<b>{contact_fmt}</b>", ParagraphStyle('R2', parent=styles['Normal'], fontName=font_bold, fontSize=10, leading=12, alignment=1))
    ]

    header_table = Table([[logo_elem, mid_p, right_p]], colWidths=[1.2 * inch, 4.8 * inch, 1.8 * inch])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOX', (0, 0), (-1, -1), 1.5, colors.black),
        ('LINEBEFORE', (2, 0), (2, 0), 1, colors.black),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 6))

    # Customer Details Box
    client_name = bill.get('Client Name', '')
    client_contact = bill.get('Client Contact/Email', bill.get('Client Email', ''))
    created_date = str(bill.get('Created Date', ''))[:10]
    
    # Format created date if standard ISO
    try:
        if "-" in created_date and len(created_date) == 10:
            parts = created_date.split("-")
            if len(parts[0]) == 4:
                created_date = f"{parts[2]}-{parts[1]}-{parts[0]}"
    except Exception:
        pass

    cust_style = ParagraphStyle('CustStyle', parent=styles['Normal'], fontName=font_regular, fontSize=11, leading=15)
    cust_data = [
        [Paragraph(f"<b>Customer's Name:-</b> {client_name}", cust_style)],
        [Paragraph(f"<b>Contact No.:-</b> {client_contact}", cust_style)],
        [Paragraph(f"<b>Date:-</b> {created_date}", cust_style)]
    ]
    cust_table = Table(cust_data, colWidths=[7.8 * inch])
    cust_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1.5, colors.black),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(cust_table)
    elements.append(Spacer(1, 8))

    # Items Table Headers
    header_sr = Paragraph('<b>Sr. No.</b>', ParagraphStyle('TH1', fontName=font_bold, fontSize=10, alignment=1))
    header_desc = Paragraph('<b>Description</b>', ParagraphStyle('TH2', fontName=font_bold, fontSize=10, alignment=1))
    header_rem = Paragraph('<b>Remark</b>', ParagraphStyle('TH3', fontName=font_bold, fontSize=10, alignment=1))
    header_price = Paragraph('<b>Price</b>', ParagraphStyle('TH4', fontName=font_bold, fontSize=10, alignment=1))

    table_rows = [[header_sr, header_desc, header_rem, header_price]]
    
    style_cell_center = ParagraphStyle('TCellC', fontName=font_regular, fontSize=10, alignment=1)
    style_cell_left = ParagraphStyle('TCellL', fontName=font_regular, fontSize=10, alignment=0)
    style_cell_right = ParagraphStyle('TCellR', fontName=font_regular, fontSize=10, alignment=2)
    style_cat_header = ParagraphStyle('TCatH', fontName=font_bold, fontSize=10.5, alignment=1)

    total_amount = 0.0
    category_row_indices = []

    if bill.get('Items JSON'):
        try:
            raw_items = json.loads(bill['Items JSON'])
            
            # Group items by category if available
            grouped_items = {}
            for item in raw_items:
                cat = item.get('category', '').strip()
                if not cat:
                    cat = 'Main Items' if len(raw_items) > 5 else ''
                if cat not in grouped_items:
                    grouped_items[cat] = []
                grouped_items[cat].append(item)

            row_idx = 1
            global_sr_counter = 1
            for cat_name, items in grouped_items.items():
                if cat_name:
                    # Category Section Header Row
                    table_rows.append(['', Paragraph(f'<b>{cat_name}</b>', style_cat_header), '', ''])
                    category_row_indices.append(row_idx)
                    row_idx += 1

                for item in items:
                    desc = item.get('description', '')
                    
                    # Generate or fetch Remark
                    remark = item.get('remark', '')
                    if not remark:
                        l = item.get('length', 1)
                        w = item.get('width', 1)
                        d = item.get('depth', 1)
                        qty = item.get('quantity', 1)
                        size = item.get('size', l * w * d)
                        
                        if l != 1 or w != 1 or d != 1:
                            if d > 1:
                                remark = f"{l} X {w} X {d}no. ={size:g}sqft"
                            else:
                                remark = f"{l} X {w} ={size:g}sqft"
                        elif qty > 1:
                            remark = f"{qty} quantity"
                        else:
                            remark = "-"

                    amt = float(item.get('amount', item.get('price', 0)))
                    total_amount += amt
                    price_str = f"{amt:,.2f}"

                    row = [
                        Paragraph(str(global_sr_counter), style_cell_center),
                        Paragraph(desc, style_cell_left),
                        Paragraph(remark, style_cell_center),
                        Paragraph(price_str, style_cell_right)
                    ]
                    table_rows.append(row)
                    global_sr_counter += 1
                    row_idx += 1

        except Exception as e:
            print("Error parsing bill items JSON:", e)

    # Subtractive Rows (Advances / Deductions) Extraction
    subtractive_rows = []
    raw_sub_rows = bill.get('subtractive_rows') or bill.get('Subtractive Rows') or bill.get('Subtractive Rows JSON') or bill.get('subtractive_json')
    if raw_sub_rows:
        try:
            if isinstance(raw_sub_rows, str):
                parsed_rows = json.loads(raw_sub_rows)
            else:
                parsed_rows = raw_sub_rows
            if isinstance(parsed_rows, list):
                for r in parsed_rows:
                    if isinstance(r, dict):
                        amt = float(r.get('amount', 0) or 0)
                        lbl = str(r.get('label', 'Advance Paid') or 'Advance Paid').strip()
                        if amt > 0:
                            subtractive_rows.append({'label': lbl, 'amount': amt})
        except Exception as err:
            print("Error parsing subtractive rows in bill:", err)

    # Fallback to single legacy subtractive row if no multiple rows found
    if not subtractive_rows:
        legacy_amt = float(bill.get('subtractive_amount', 0) or bill.get('Subtractive Amount', 0) or 0)
        if legacy_amt > 0:
            legacy_lbl = str(bill.get('subtractive_label', '') or bill.get('Subtractive Label', '') or 'Advance Paid').strip()
            if not legacy_lbl:
                legacy_lbl = "Advance Paid"
            subtractive_rows.append({'label': legacy_lbl, 'amount': legacy_amt})

    total_subtractive = sum(r['amount'] for r in subtractive_rows)

    style_total_label = ParagraphStyle('TotLbl', fontName=font_bold, fontSize=10, alignment=1)
    style_total_val = ParagraphStyle('TotVal', fontName=font_bold, fontSize=10, alignment=2)
    style_deduct_label = ParagraphStyle('DedLbl', fontName=font_bold, fontSize=10, alignment=1, textColor=colors.HexColor("#D32F2F"))
    style_deduct_val = ParagraphStyle('DedVal', fontName=font_bold, fontSize=10, alignment=2, textColor=colors.HexColor("#D32F2F"))
    style_final_label = ParagraphStyle('FinLbl', fontName=font_bold, fontSize=10.5, alignment=1)
    style_final_val = ParagraphStyle('FinVal', fontName=font_bold, fontSize=10.5, alignment=2)

    total_row_indices = []

    if subtractive_rows:
        # 1. Subtotal Row
        idx1 = len(table_rows)
        table_rows.append(['', Paragraph('<b>SUB TOTAL (In INR)</b>', style_total_label), '', Paragraph(f'<b>{total_amount:,.2f}</b>', style_total_val)])
        total_row_indices.append(idx1)

        # 2. Subtractive Deduction Rows
        for r in subtractive_rows:
            idx = len(table_rows)
            table_rows.append(['', Paragraph(f'<b>Less: {r["label"]}</b>', style_deduct_label), '', Paragraph(f'<b>- {r["amount"]:,.2f}</b>', style_deduct_val)])
            total_row_indices.append(idx)

        # 3. Final Total Row
        final_amt = max(0.0, total_amount - total_subtractive)
        idx_fin = len(table_rows)
        table_rows.append(['', Paragraph('<b>FINAL TOTAL (In INR)</b>', style_final_label), '', Paragraph(f'<b>{final_amt:,.2f}</b>', style_final_val)])
        total_row_indices.append(idx_fin)
    else:
        total_str = f"{total_amount:,.2f}" if total_amount > 0 else f"{float(bill.get('Amount', 0)):,.2f}"
        idx1 = len(table_rows)
        table_rows.append(['', Paragraph('<b>TOTAL (In INR)</b>', style_total_label), '', Paragraph(f'<b>{total_str}</b>', style_total_val)])
        total_row_indices.append(idx1)

    # Main Table Setup
    items_table = Table(table_rows, colWidths=[0.8 * inch, 2.5 * inch, 3.2 * inch, 1.3 * inch], repeatRows=1)
    table_styles = [
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LINEBELOW', (0, 0), (-1, 0), 1.5, colors.black),
    ]

    for cat_idx in category_row_indices:
        table_styles.append(('SPAN', (0, cat_idx), (3, cat_idx)))
        table_styles.append(('ALIGN', (0, cat_idx), (3, cat_idx), 'CENTER'))

    for r_idx in total_row_indices:
        table_styles.append(('SPAN', (0, r_idx), (2, r_idx)))

    first_total_idx = total_row_indices[0]
    table_styles.append(('LINEABOVE', (0, first_total_idx), (-1, first_total_idx), 1.5, colors.black))

    items_table.setStyle(TableStyle(table_styles))
    elements.append(items_table)
    elements.append(Spacer(1, 10))

    # Footer Signatures Box
    sig_path = os.path.join("assets", "signature.png")
    if os.path.exists(sig_path):
        sig_elem = RLImage(sig_path, width=1.5 * inch, height=0.5 * inch)
    else:
        sig_elem = Paragraph("", style_cell_center)

    footer_style_left = ParagraphStyle('FLeft', fontName=font_bold, fontSize=10, alignment=0)
    footer_style_right = ParagraphStyle('FRight', fontName=font_bold, fontSize=10, alignment=2)

    footer_data = [
        [
            Paragraph('<b>Customer Signature</b>', footer_style_left),
            sig_elem,
            Paragraph(f'<b>For {business_name}</b>', footer_style_right)
        ]
    ]
    footer_table = Table(footer_data, colWidths=[2.5 * inch, 2.5 * inch, 2.8 * inch])
    footer_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1.5, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
        ('ALIGN', (2, 0), (2, 0), 'RIGHT'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(footer_table)

    # Build Document
    doc.build(elements)
    buffer.seek(0)
    return buffer

def save_pdf_to_file(bill, output_path=None, column_config=None, style_config=None):
    """Save PDF bill directly to a local output file in 'invoices/' directory"""
    if not output_path:
        invoices_dir = "invoices"
        os.makedirs(invoices_dir, exist_ok=True)
        b_num = str(bill.get('Bill Number', 'INV')).replace('/', '_')
        c_name = str(bill.get('Client Name', 'Customer')).replace(' ', '_')
        output_path = os.path.join(invoices_dir, f"{b_num}_{c_name}.pdf")
    else:
        parent_dir = os.path.dirname(output_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

    pdf_buffer = generate_pdf_bill(bill, column_config=column_config, style_config=style_config)
    with open(output_path, "wb") as f:
        f.write(pdf_buffer.getvalue())

    return output_path
    return os.path.abspath(output_path)
