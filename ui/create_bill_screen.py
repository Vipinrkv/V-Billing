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


class CreateBillScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.item_rows = []
        self.dialog = None
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()
        self.item_rows.clear()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))

        # Title
        title_label = MDLabel(
            text="📝 Create New Invoice",
            font_style="H6",
            bold=True,
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            size_hint_y=None,
            height=dp(32)
        )
        main_layout.add_widget(title_label)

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
        self.notes_field = MDTextField(
            hint_text="Notes / Instructions",
            icon_left="note-text-outline",
            **TEXT_FIELD_KWARGS
        )

        info_card.add_widget(self.bill_num_field)
        info_card.add_widget(self.client_name_field)
        info_card.add_widget(self.client_phone_field)
        info_card.add_widget(self.notes_field)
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

        # Total Amount Box
        self.total_card = MDCard(
            orientation='horizontal',
            padding=dp(14),
            size_hint_y=None,
            height=dp(56),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(8)]
        )
        self.total_card.add_widget(
            MDLabel(text="TOTAL AMOUNT:", font_style="Subtitle1", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN)
        )
        self.total_label = MDLabel(
            text="₹0.00",
            font_style="H6",
            bold=True,
            halign="right",
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE
        )
        self.total_card.add_widget(self.total_label)
        form_box.add_widget(self.total_card)

        # Submit Action Button
        submit_btn = MDRaisedButton(
            text="💾 Save Invoice (Offline & Sync)",
            font_style="Button",
            size_hint_y=None,
            height=dp(50),
            md_bg_color=THEME_BTN_BG,
            on_release=self.save_invoice
        )
        form_box.add_widget(submit_btn)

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

    def recalculate_total(self, *args):
        total = 0.0
        for row in self.item_rows:
            data = row.get_data()
            if data:
                total += data.get('amount', 0)
        self.total_label.text = f"₹{total:,.2f}"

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

        total_amt = sum([i['amount'] for i in items])

        if not c_name or not items or total_amt <= 0:
            self.show_dialog("Missing Information", "Please enter Customer Name and at least one line item with a price.")
            return

        bill_id = str(uuid.uuid4())
        items_json = json.dumps(items)
        due_date_str = (datetime.now() + timedelta(days=30)).strftime("%d-%m-%Y")

        # 1. Save locally (offline-first)
        success = self.db.add_bill(
            bill_id=bill_id,
            user_email="info@vishwakarmaenterprises.com",
            bill_number=b_num,
            client_name=c_name,
            client_email=c_phone,
            amount=total_amt,
            description=notes,
            due_date=due_date_str,
            items_json=items_json,
            synced=False
        )

        if success:
            # Also generate local PDF file
            saved_bill = self.db.get_user_bills()
            if saved_bill:
                try:
                    save_pdf_to_file(saved_bill[0])
                except Exception as pdf_err:
                    print(f"Error pre-generating PDF: {pdf_err}")

            # 2. Trigger non-blocking background sync
            SyncService.sync_in_background()

            self.show_dialog(
                "Invoice Saved Successfully",
                f"Invoice {b_num} has been saved locally offline.\n\nBackground cloud sync initiated.",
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

