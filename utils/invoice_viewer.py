# utils/invoice_viewer.py
import json
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDRectangleFlatButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp

from utils.theme import (
    THEME_CARD_BG, THEME_TEXT_MAIN, COLOR_ROYAL_BLUE, COLOR_AZURE_BLUE, COLOR_SKY_BLUE, COLOR_PASTEL_ICE
)

def show_invoice_details_dialog(parent_screen, bill, on_pdf_export=None):
    """Display clean modal preview dialog with full invoice details, column customizer toggles and PDF export button"""
    b_num = bill.get('Bill Number', 'INV-000')
    c_name = bill.get('Client Name', 'Customer')
    c_phone = bill.get('Client Contact/Email') or bill.get('Client Email', '')
    amt_val = float(bill.get('Amount', 0)) if bill.get('Amount') else 0.0
    created_date = str(bill.get('Created Date', ''))[:10]
    is_synced = bill.get('synced', False)
    notes = bill.get('Description', '')

    items = []
    items_json = bill.get('Items JSON', '[]')
    if isinstance(items_json, str):
        try:
            items = json.loads(items_json)
        except Exception:
            items = []
    elif isinstance(items_json, list):
        items = items_json

    # Column Toggles State
    col_config = {
        "show_category": True,
        "show_remark": True,
        "show_price": True
    }

    # Main Container
    content_box = MDBoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None, padding=[0, dp(2), 0, dp(2)])
    content_box.bind(minimum_height=content_box.setter('height'))

    # Customer & Status Info Card
    info_card = MDCard(
        orientation='vertical',
        padding=dp(8),
        spacing=dp(2),
        size_hint_y=None,
        height=dp(68),
        md_bg_color=(0.13, 0.28, 0.52, 0.95),
        radius=[dp(8)]
    )
    info_card.add_widget(MDLabel(text=f"👤 Customer: {c_name}", font_style="Subtitle2", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN))
    info_card.add_widget(MDLabel(text=f"📞 Contact: {c_phone} • 📅 Date: {created_date}", font_style="Caption", theme_text_color="Custom", text_color=COLOR_PASTEL_ICE))
    
    status_str = "🟢 Synced to Google Sheets" if is_synced else "🟠 Saved Offline (Unsynced)"
    status_col = (0.4, 0.9, 0.5, 1) if is_synced else (1, 0.8, 0.3, 1)
    info_card.add_widget(MDLabel(text=status_str, font_style="Caption", bold=True, theme_text_color="Custom", text_color=status_col))
    content_box.add_widget(info_card)

    if notes:
        notes_card = MDCard(orientation='vertical', padding=dp(6), size_hint_y=None, height=dp(36), md_bg_color=(0.12, 0.25, 0.48, 0.7), radius=[dp(6)])
        notes_card.add_widget(MDLabel(text=f"📝 Notes: {notes}", font_style="Caption", italic=True, theme_text_color="Custom", text_color=COLOR_PASTEL_ICE))
        content_box.add_widget(notes_card)

    # Column Customizer Header & Toggle Buttons
    col_custom_hdr = MDBoxLayout(orientation='vertical', spacing=dp(4), size_hint_y=None, height=dp(52))
    col_custom_hdr.add_widget(MDLabel(text="⚙️ Choose Columns to Display & Print:", font_style="Caption", bold=True, theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))

    toggles_row = MDBoxLayout(orientation='horizontal', spacing=dp(4), size_hint_y=None, height=dp(30))
    
    btn_cat = MDRectangleFlatButton(text="[✓] Category", font_size=dp(10), theme_text_color="Custom", text_color=COLOR_AZURE_BLUE, line_color=COLOR_AZURE_BLUE)
    btn_rem = MDRectangleFlatButton(text="[✓] Remark", font_size=dp(10), theme_text_color="Custom", text_color=COLOR_AZURE_BLUE, line_color=COLOR_AZURE_BLUE)
    btn_price = MDRectangleFlatButton(text="[✓] Price", font_size=dp(10), theme_text_color="Custom", text_color=COLOR_AZURE_BLUE, line_color=COLOR_AZURE_BLUE)

    items_box = MDBoxLayout(orientation='vertical', spacing=dp(6), size_hint_y=None)
    items_box.bind(minimum_height=items_box.setter('height'))

    def rebuild_items_preview():
        items_box.clear_widgets()
        if items:
            for idx, item in enumerate(items, 1):
                cat = item.get('category', 'General')
                desc = item.get('description', '')
                rem = item.get('remark', '')
                price = float(item.get('price', 0) or item.get('amount', 0))

                parts = [f"{idx}. "]
                if col_config["show_category"] and cat:
                    parts.append(f"[{cat}] ")
                parts.append(desc or "Item")

                if col_config["show_remark"] and rem:
                    parts.append(f"\n   Size/Remark: {rem}")

                item_text = "".join(parts)

                row_card = MDCard(
                    orientation='horizontal',
                    padding=dp(8),
                    spacing=dp(6),
                    size_hint_y=None,
                    height=dp(48) if not (col_config["show_remark"] and rem) else dp(54),
                    md_bg_color=(0.12, 0.26, 0.50, 0.9),
                    radius=[dp(6)]
                )
                lbl_detail = MDLabel(text=item_text, font_style="Caption", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN)
                row_card.add_widget(lbl_detail)

                if col_config["show_price"]:
                    lbl_price = MDLabel(text=f"₹{price:,.2f}", font_style="Caption", bold=True, halign="right", theme_text_color="Custom", text_color=COLOR_AZURE_BLUE, size_hint_x=None, width=dp(80))
                    row_card.add_widget(lbl_price)

                items_box.add_widget(row_card)
        else:
            items_box.add_widget(MDLabel(text="No line items breakdown recorded.", font_style="Caption", italic=True, theme_text_color="Custom", text_color=COLOR_PASTEL_ICE, size_hint_y=None, height=dp(24)))

    def toggle_cat(*args):
        col_config["show_category"] = not col_config["show_category"]
        btn_cat.text = "[✓] Category" if col_config["show_category"] else "[  ] Category"
        rebuild_items_preview()

    def toggle_rem(*args):
        col_config["show_remark"] = not col_config["show_remark"]
        btn_rem.text = "[✓] Remark" if col_config["show_remark"] else "[  ] Remark"
        rebuild_items_preview()

    def toggle_price(*args):
        col_config["show_price"] = not col_config["show_price"]
        btn_price.text = "[✓] Price" if col_config["show_price"] else "[  ] Price"
        rebuild_items_preview()

    btn_cat.on_release = toggle_cat
    btn_rem.on_release = toggle_rem
    btn_price.on_release = toggle_price

    toggles_row.add_widget(btn_cat)
    toggles_row.add_widget(btn_rem)
    toggles_row.add_widget(btn_price)
    col_custom_hdr.add_widget(toggles_row)
    content_box.add_widget(col_custom_hdr)

    # Initial Render of Items Preview
    rebuild_items_preview()
    content_box.add_widget(items_box)

    # Subtractive Rows Cards
    sub_rows = []
    raw_sub = bill.get('subtractive_rows') or bill.get('Subtractive Rows')
    if raw_sub:
        if isinstance(raw_sub, str):
            try:
                sub_rows = json.loads(raw_sub)
            except Exception:
                sub_rows = []
        elif isinstance(raw_sub, list):
            sub_rows = raw_sub

    if not sub_rows:
        legacy_amt = float(bill.get('subtractive_amount', 0) or 0)
        if legacy_amt > 0:
            legacy_lbl = bill.get('subtractive_label', 'Advance Paid') or 'Advance Paid'
            sub_rows = [{"label": legacy_lbl, "amount": legacy_amt}]

    for sr in sub_rows:
        sr_amt = float(sr.get('amount', 0) or 0)
        sr_lbl = sr.get('label', 'Advance Paid') or 'Advance Paid'
        if sr_amt > 0:
            sub_card = MDCard(orientation='horizontal', padding=dp(6), size_hint_y=None, height=dp(30), md_bg_color=(0.3, 0.1, 0.1, 0.7), radius=[dp(6)])
            sub_card.add_widget(MDLabel(text=f"Less: {sr_lbl}", font_style="Caption", bold=True, theme_text_color="Custom", text_color=(1, 0.5, 0.5, 1)))
            sub_card.add_widget(MDLabel(text=f"- ₹{sr_amt:,.2f}", font_style="Caption", bold=True, halign="right", theme_text_color="Custom", text_color=(1, 0.5, 0.5, 1)))
            content_box.add_widget(sub_card)

    has_deductions = any(float(sr.get('amount', 0) or 0) > 0 for sr in sub_rows)

    # Grand Total Banner
    total_card = MDCard(
        orientation='horizontal',
        padding=dp(10),
        size_hint_y=None,
        height=dp(44),
        md_bg_color=(0.08, 0.20, 0.40, 1),
        radius=[dp(8)]
    )
    total_card.add_widget(MDLabel(text="Final Invoice Amount:" if has_deductions else "Total Invoice Amount:", font_style="Subtitle1", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN))
    total_card.add_widget(MDLabel(text=f"₹{amt_val:,.2f}", font_style="H6", bold=True, halign="right", theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
    content_box.add_widget(total_card)

    scroll = MDScrollView(size_hint=(1, None), height=dp(340))
    scroll.add_widget(content_box)

    def close_dlg(inst):
        if hasattr(parent_screen, 'dialog') and parent_screen.dialog:
            parent_screen.dialog.dismiss()

    def do_export_pdf(inst):
        if hasattr(parent_screen, 'dialog') and parent_screen.dialog:
            parent_screen.dialog.dismiss()
        if on_pdf_export:
            on_pdf_export(bill, col_config)

    def do_edit_bill(inst):
        if hasattr(parent_screen, 'dialog') and parent_screen.dialog:
            parent_screen.dialog.dismiss()
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if app and hasattr(app, 'create_screen'):
            app.create_screen.load_bill_for_editing(bill)

    buttons = [
        MDRaisedButton(text="✏️ Edit", md_bg_color=(0.9, 0.5, 0.1, 1), on_release=do_edit_bill),
        MDRaisedButton(text="📄 Export PDF", md_bg_color=COLOR_ROYAL_BLUE, on_release=do_export_pdf),
        MDRectangleFlatButton(text="Close", theme_text_color="Custom", text_color=THEME_TEXT_MAIN, line_color=COLOR_SKY_BLUE, on_release=close_dlg)
    ]

    parent_screen.dialog = MDDialog(
        title=f"🧾 Invoice Preview: {b_num}",
        type="custom",
        content_cls=scroll,
        buttons=buttons
    )
    parent_screen.dialog.open()
