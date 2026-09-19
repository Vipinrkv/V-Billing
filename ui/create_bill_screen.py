# ui/create_bill_screen.py
import json
import uuid
from datetime import datetime, timedelta
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDRectangleFlatButton
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp

from utils.local_db import LocalDB
from utils.sync_service import SyncService
from utils.billing import save_pdf_to_file
from utils.theme import (
    THEME_CARD_BG, THEME_TEXT_MAIN, THEME_TEXT_SUBTITLE,
    THEME_BTN_BG, THEME_BTN_TEXT, COLOR_ROYAL_BLUE, COLOR_AZURE_BLUE, TEXT_FIELD_KWARGS
)

class ItemRowWidget(MDBoxLayout):
    def __init__(self, index, on_price_change=None, on_remove=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = dp(6)
        self.padding = dp(4)
        self.size_hint_y = None
        self.height = dp(165)
        self.on_price_change = on_price_change

        # Card container with user navy theme (#2C5EAD)
        self.card = MDCard(
            orientation='vertical',
            padding=dp(12),
            spacing=dp(10),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(10)]
        )

        row1 = MDBoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(58))
        
        self.cat_field = MDTextField(
            text="",
            hint_text="Category",
            size_hint_x=0.36,
            **TEXT_FIELD_KWARGS
        )
        self.desc_field = MDTextField(
            text="",
            hint_text="Item Description",
            size_hint_x=0.50,
            **TEXT_FIELD_KWARGS
        )
        remove_btn = MDIconButton(
            icon="trash-can-outline",
            theme_icon_color="Custom",
            icon_color=(1, 0.4, 0.4, 1),
            size_hint_x=None,
            width=dp(40),
            on_release=lambda x: on_remove(self) if on_remove else None
        )
        row1.add_widget(self.cat_field)
        row1.add_widget(self.desc_field)
        row1.add_widget(remove_btn)

        row2 = MDBoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(58))
        self.remark_field = MDTextField(
            text="",
            hint_text="Remark / Size",
            size_hint_x=0.62,
            **TEXT_FIELD_KWARGS
        )
        self.price_field = MDTextField(
            text="",
            hint_text="Price (₹)",
            size_hint_x=0.38,
            input_filter="float",
            **TEXT_FIELD_KWARGS
        )
        self.price_field.bind(text=self.trigger_price_update)

        row2.add_widget(self.remark_field)
        row2.add_widget(self.price_field)

        self.card.add_widget(row1)
        self.card.add_widget(row2)
        self.add_widget(self.card)

    def trigger_price_update(self, instance, text):
        if self.on_price_change:
            self.on_price_change()

    def get_data(self):
        desc = self.desc_field.text.strip()
        try:
            price = float(self.price_field.text or 0)
        except ValueError:
            price = 0.0

        if desc or price > 0:
            return {
                "category": self.cat_field.text.strip() or "General",
                "description": desc,
                "remark": self.remark_field.text.strip(),
                "price": price,
                "amount": price
            }
        return None


class SubtractiveRowWidget(MDBoxLayout):
    def __init__(self, label="Advance Paid", amount="", on_remove=None, on_change=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.spacing = dp(8)
        self.size_hint_y = None
        self.height = dp(54)
        self.on_remove = on_remove
        self.on_change = on_change

        self.label_field = MDTextField(
            text=str(label),
            hint_text="Label (e.g. Advance / Discount)",
            size_hint_x=0.55,
            **TEXT_FIELD_KWARGS
        )
        self.amount_field = MDTextField(
            text=str(amount) if amount else "",
            hint_text="Amount (₹)",
            size_hint_x=0.35,
            input_filter="float",
            **TEXT_FIELD_KWARGS
        )
        remove_btn = MDIconButton(
            icon="close-circle-outline",
            theme_icon_color="Custom",
            icon_color=(1, 0.4, 0.4, 1),
            size_hint_x=None,
            width=dp(40),
            on_release=lambda x: on_remove(self) if on_remove else None
        )
        if on_change:
            self.label_field.bind(text=lambda inst, val: on_change())
            self.amount_field.bind(text=lambda inst, val: on_change())

        self.add_widget(self.label_field)
        self.add_widget(self.amount_field)
        self.add_widget(remove_btn)

    def get_data(self):
        lbl = self.label_field.text.strip()
        try:
            amt = float(self.amount_field.text or 0.0)
        except ValueError:
            amt = 0.0
        if amt > 0 or lbl:
            return {"label": lbl or "Advance Paid", "amount": amt}
        return None


class CreateBillScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.item_rows = []
        self.subtractive_rows = []
        self.dialog = None
        self.editing_bill_id = None
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()
        self.item_rows.clear()
        self.subtractive_rows.clear()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))

        # Title
        self.title_label = MDLabel(
            text="📝 Create New Invoice" if not self.editing_bill_id else f"✏️ Edit Invoice: {self.bill_num_field.text if hasattr(self, 'bill_num_field') else ''}",
            font_style="H6",
            bold=True,
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            size_hint_y=None,
            height=dp(32)
        )
        main_layout.add_widget(self.title_label)

        # Scroll Form Area
        scroll = MDScrollView()
        form_box = MDBoxLayout(orientation='vertical', spacing=dp(16), size_hint_y=None, padding=[0, 0, 0, dp(24)])
        form_box.bind(minimum_height=form_box.setter('height'))

        # Customer & Bill Details Card
        info_card = MDCard(
            orientation='vertical',
            padding=dp(14),
            spacing=dp(14),
            size_hint_y=None,
            height=dp(340),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(10)]
        )

        # Customer Quick Select Button
        cust_btn = MDRectangleFlatButton(
            text="👤 Select Saved Customer",
            size_hint_x=1,
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            line_color=COLOR_AZURE_BLUE,
            on_release=self.open_customer_selection_dialog
        )
        info_card.add_widget(cust_btn)

        now_str = datetime.now().strftime('%Y%m%d%H%M%S')
        self.bill_num_field = MDTextField(
            text=f"INV-{now_str}",
            hint_text="Invoice Number",
            icon_left="file-document-outline",
            **TEXT_FIELD_KWARGS
        )
        self.client_name_field = MDTextField(
            hint_text="Customer Name",
            icon_left="account-outline",
            **TEXT_FIELD_KWARGS
        )
        self.client_phone_field = MDTextField(
            hint_text="Contact Number",
            icon_left="phone-outline",
            **TEXT_FIELD_KWARGS
        )
        self.client_name_field.bind(text=self.on_client_name_text_change)
        self.client_phone_field.bind(text=self.on_client_phone_text_change)

        self.notes_field = MDTextField(
            hint_text="Notes / Instructions",
            icon_left="note-text-outline",
            **TEXT_FIELD_KWARGS
        )

        info_card.add_widget(self.bill_num_field)
        info_card.add_widget(self.client_name_field)
        info_card.add_widget(self.client_phone_field)
        info_card.add_widget(self.notes_field)
        info_card.height = dp(390)
        form_box.add_widget(info_card)

        # Items Section Header & Add Button
        items_hdr_box = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(38))
        items_hdr_box.add_widget(
            MDLabel(
                text="📦 Line Items",
                font_style="Subtitle1",
                bold=True,
                theme_text_color="Custom",
                text_color=COLOR_AZURE_BLUE
            )
        )
        add_item_btn = MDRectangleFlatButton(
            text="+ Add Item",
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            line_color=COLOR_ROYAL_BLUE,
            on_release=lambda x: self.add_item_row()
        )
        items_hdr_box.add_widget(add_item_btn)
        form_box.add_widget(items_hdr_box)

        # Item Rows Container
        self.items_container = MDBoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None)
        self.items_container.bind(minimum_height=self.items_container.setter('height'))
        form_box.add_widget(self.items_container)

        # Add initial 3 item rows
        for i in range(3):
            self.add_item_row(recalculate=False)

        # Subtractive Rows Section
        self.subtractive_card = MDCard(
            orientation='vertical',
            padding=dp(12),
            spacing=dp(8),
            size_hint_y=None,
            md_bg_color=THEME_CARD_BG,
            radius=[dp(8)]
        )
        self.subtractive_card.bind(minimum_height=self.subtractive_card.setter('height'))
        sub_hdr = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(30))
        sub_hdr.add_widget(MDLabel(text="➖ Subtractive Rows (Advance / Discount)", font_style="Caption", bold=True, theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
        btn_add_sub = MDRectangleFlatButton(
            text="+ Add Deduction",
            font_size=dp(10),
            size_hint_x=None,
            width=dp(130),
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            line_color=COLOR_AZURE_BLUE,
            on_release=lambda x: self.add_subtractive_row()
        )
        sub_hdr.add_widget(btn_add_sub)
        self.subtractive_card.add_widget(sub_hdr)

        self.subtractive_container = MDBoxLayout(orientation='vertical', spacing=dp(6), size_hint_y=None)
        self.subtractive_container.bind(minimum_height=self.subtractive_container.setter('height'))
        self.subtractive_card.add_widget(self.subtractive_container)

        form_box.add_widget(self.subtractive_card)

        # Total Amount Box
        self.total_card = MDCard(
            orientation='vertical',
            padding=dp(14),
            spacing=dp(4),
            size_hint_y=None,
            height=dp(70),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(8)]
        )
        t_row1 = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(20))
        t_row1.add_widget(MDLabel(text="Subtotal:", font_style="Caption", theme_text_color="Custom", text_color=THEME_TEXT_SUBTITLE))
        self.subtotal_label = MDLabel(text="₹0.00", font_style="Caption", bold=True, halign="right", theme_text_color="Custom", text_color=THEME_TEXT_MAIN)
        t_row1.add_widget(self.subtotal_label)

        t_row2 = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(28))
        t_row2.add_widget(MDLabel(text="TOTAL AMOUNT:", font_style="Subtitle1", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN))
        self.total_label = MDLabel(
            text="₹0.00",
            font_style="H6",
            bold=True,
            halign="right",
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE
        )
        t_row2.add_widget(self.total_label)

        self.total_card.add_widget(t_row1)
        self.total_card.add_widget(t_row2)
        form_box.add_widget(self.total_card)

        # Submit Action Button
        self.submit_btn = MDRaisedButton(
            text="💾 Save Invoice (Offline & Sync)" if not self.editing_bill_id else "💾 Update Invoice",
            font_style="Button",
            size_hint_y=None,
            height=dp(50),
            md_bg_color=THEME_BTN_BG,
            on_release=self.save_invoice
        )
        form_box.add_widget(self.submit_btn)

        scroll.add_widget(form_box)
        main_layout.add_widget(scroll)

        self.add_widget(main_layout)
        self.recalculate_total()

    def add_item_row(self, recalculate=True):
        idx = len(self.item_rows)
        row = ItemRowWidget(
            index=idx,
            on_price_change=self.recalculate_total,
            on_remove=self.remove_item_row
        )
        self.item_rows.append(row)
        self.items_container.add_widget(row)
        if recalculate:
            self.recalculate_total()

    def remove_item_row(self, row):
        if len(self.item_rows) > 1:
            self.item_rows.remove(row)
            self.items_container.remove_widget(row)
            self.recalculate_total()

    def add_subtractive_row(self, label="Advance Paid", amount="", recalculate=True):
        row = SubtractiveRowWidget(
            label=label,
            amount=amount,
            on_remove=self.remove_subtractive_row,
            on_change=self.recalculate_total
        )
        self.subtractive_rows.append(row)
        self.subtractive_container.add_widget(row)
        if recalculate:
            self.recalculate_total()

    def remove_subtractive_row(self, row):
        if row in self.subtractive_rows:
            self.subtractive_rows.remove(row)
            self.subtractive_container.remove_widget(row)
            self.recalculate_total()

    def recalculate_total(self, *args):
        subtotal = 0.0
        for row in self.item_rows:
            data = row.get_data()
            if data:
                subtotal += data.get('amount', 0)
        
        total_deductions = 0.0
        for s_row in self.subtractive_rows:
            s_data = s_row.get_data()
            if s_data:
                total_deductions += s_data.get('amount', 0.0)

        final_total = max(0.0, subtotal - total_deductions)
        self.subtotal_label.text = f"₹{subtotal:,.2f}"
        self.total_label.text = f"₹{final_total:,.2f}"

    def on_client_name_text_change(self, instance, value):
        if not value or not hasattr(self, 'client_phone_field'): return
        customers = self.db.get_saved_customers()
        target = value.strip().lower()
        for c in customers:
            if c['name'].lower() == target and c['phone']:
                if self.client_phone_field.text != c['phone']:
                    self.client_phone_field.text = c['phone']
                break

    def on_client_phone_text_change(self, instance, value):
        if not value or not hasattr(self, 'client_name_field'): return
        customers = self.db.get_saved_customers()
        target = value.strip()
        for c in customers:
            if c['phone'] and c['phone'].strip() == target:
                if self.client_name_field.text != c['name']:
                    self.client_name_field.text = c['name']
                break

    def open_customer_selection_dialog(self, *args):
        customers = self.db.get_saved_customers()
        if not customers:
            self.show_dialog("No Saved Customers", "No saved customers found in previous bills.")
            return

        from kivymd.uix.list import MDList, OneLineListItem
        from kivymd.uix.button import MDFlatButton
        from kivymd.uix.dialog import MDDialog

        content_list = MDList()
        for c in customers:
            display_text = f"👤 {c['name']} (📞 {c['phone']})" if c['phone'] else f"👤 {c['name']}"
            item = OneLineListItem(
                text=display_text,
                on_release=lambda x, cust=c: self.select_customer(cust)
            )
            content_list.add_widget(item)

        scroll = MDScrollView(size_hint=(1, None), height=dp(250))
        scroll.add_widget(content_list)

        self.cust_dialog = MDDialog(
            title="👤 Select Saved Customer",
            type="custom",
            content_cls=scroll,
            buttons=[
                MDFlatButton(text="Cancel", on_release=lambda x: self.cust_dialog.dismiss())
            ]
        )
        self.cust_dialog.open()

    def select_customer(self, customer):
        if hasattr(self, 'cust_dialog') and self.cust_dialog:
            self.cust_dialog.dismiss()
        self.client_name_field.text = customer.get('name', '')
        self.client_phone_field.text = customer.get('phone', '')

    def load_bill_for_editing(self, bill):
        self.editing_bill_id = bill.get('Bill ID') or bill.get('Bill Number')
        self.build_ui()
        self.title_label.text = f"✏️ Edit Invoice: {bill.get('Bill Number', '')}"
        self.bill_num_field.text = bill.get('Bill Number', '')
        self.client_name_field.text = bill.get('Client Name', '')
        self.client_phone_field.text = bill.get('Client Contact/Email') or bill.get('Client Email', '')
        self.notes_field.text = bill.get('Description', '')

        # Load Items
        self.item_rows.clear()
        self.items_container.clear_widgets()

        items_raw = bill.get('Items JSON', '[]')
        try:
            items = json.loads(items_raw) if isinstance(items_raw, str) else items_raw
        except Exception:
            items = []

        if items:
            for it in items:
                row = ItemRowWidget(
                    index=len(self.item_rows),
                    on_price_change=self.recalculate_total,
                    on_remove=self.remove_item_row
                )
                row.cat_field.text = it.get('category', 'General')
                row.desc_field.text = it.get('description', '')
                row.remark_field.text = it.get('remark', '')
                price_val = it.get('price', it.get('amount', 0.0))
                row.price_field.text = str(price_val) if price_val > 0 else ""
                self.item_rows.append(row)
                self.items_container.add_widget(row)
        else:
            self.add_item_row(recalculate=False)

        # Load Subtractive rows
        for r in list(self.subtractive_rows):
            self.remove_subtractive_row(r)

        sub_rows = bill.get('subtractive_rows') or []
        if isinstance(sub_rows, str):
            try:
                sub_rows = json.loads(sub_rows)
            except Exception:
                sub_rows = []

        if sub_rows:
            for sr in sub_rows:
                self.add_subtractive_row(
                    label=sr.get('label', 'Advance Paid'),
                    amount=sr.get('amount', ''),
                    recalculate=False
                )
        else:
            sub_amt = float(bill.get('subtractive_amount', 0.0) or 0.0)
            sub_lbl = bill.get('subtractive_label', 'Advance Paid') or 'Advance Paid'
            if sub_amt > 0:
                self.add_subtractive_row(label=sub_lbl, amount=str(sub_amt), recalculate=False)

        self.recalculate_total()

    def save_invoice(self, instance):
        c_name = self.client_name_field.text.strip()
        c_phone = self.client_phone_field.text.strip()
        b_num = self.bill_num_field.text.strip() or f"INV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        notes = self.notes_field.text.strip()

        items = []
        for row in self.item_rows:
            data = row.get_data()
            if data:
                items.append(data)

        subtotal_amt = sum([i['amount'] for i in items])
        
        sub_rows_data = []
        for s_row in self.subtractive_rows:
            d = s_row.get_data()
            if d and d.get('amount', 0) > 0:
                sub_rows_data.append(d)

        total_sub_amt = sum(r['amount'] for r in sub_rows_data)
        sub_labels = [r['label'] for r in sub_rows_data]
        sub_lbl = ", ".join(sub_labels) if sub_labels else ("Advance Paid" if total_sub_amt > 0 else "")
        final_total = max(0.0, subtotal_amt - total_sub_amt)

        if not c_name or not items or subtotal_amt <= 0:
            self.show_dialog("Missing Information", "Please enter Customer Name and at least one line item with a price.")
            return

        items_json = json.dumps(items)
        due_date_str = (datetime.now() + timedelta(days=30)).strftime("%d-%m-%Y")

        if self.editing_bill_id:
            # Update existing bill
            success = self.db.update_bill(
                bill_id=self.editing_bill_id,
                bill_number=b_num,
                client_name=c_name,
                client_email=c_phone,
                amount=final_total,
                description=notes,
                due_date=due_date_str,
                items_json=items_json,
                subtractive_label=sub_lbl,
                subtractive_amount=total_sub_amt,
                subtractive_rows=sub_rows_data
            )
            dialog_msg = f"Invoice {b_num} updated successfully."
            self.editing_bill_id = None
        else:
            # Add new bill
            bill_id = str(uuid.uuid4())
            success = self.db.add_bill(
                bill_id=bill_id,
                user_email="info@vishwakarmaenterprises.com",
                bill_number=b_num,
                client_name=c_name,
                client_email=c_phone,
                amount=final_total,
                description=notes,
                due_date=due_date_str,
                items_json=items_json,
                synced=False,
                subtractive_label=sub_lbl,
                subtractive_amount=total_sub_amt,
                subtractive_rows=sub_rows_data
            )
            dialog_msg = f"Invoice {b_num} has been saved locally offline.\n\nBackground cloud sync initiated."

        if success:
            saved_bills = self.db.get_user_bills()
            if saved_bills:
                try:
                    save_pdf_to_file(saved_bills[0])
                except Exception as pdf_err:
                    print(f"Error pre-generating PDF: {pdf_err}")

            SyncService.sync_in_background()

            self.show_dialog(
                "Invoice Saved Successfully",
                dialog_msg,
                on_dismiss=self.reset_form
            )
        else:
            self.show_dialog("Error", "Failed to save invoice to local database.")

    def reset_form(self):
        self.build_ui()
        from kivymd.app import MDApp
        app = MDApp.get_running_app()
        if app:
            if hasattr(app, 'dashboard_screen'):
                app.dashboard_screen.build_ui()
            if hasattr(app, 'review_screen'):
                app.review_screen.build_ui()

    def show_dialog(self, title, text, on_dismiss=None):
        def close_dialog(inst):
            self.dialog.dismiss()
            if on_dismiss:
                on_dismiss()

        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDRaisedButton(text="OK", md_bg_color=(0.15, 0.39, 0.92, 1), on_release=close_dialog)
            ]
        )
        self.dialog.open()

