# ui/review_bills_screen.py
import json
import os
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDRectangleFlatIconButton, MDRectangleFlatButton
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp

from utils.local_db import LocalDB
from utils.billing import save_pdf_to_file
from utils.sync_service import SyncService
from utils.invoice_viewer import show_invoice_details_dialog
from utils.theme import (
    THEME_CARD_BG, THEME_TEXT_MAIN, THEME_TEXT_SUBTITLE,
    THEME_BTN_BG, THEME_BTN_TEXT, COLOR_ROYAL_BLUE, COLOR_AZURE_BLUE, COLOR_PASTEL_ICE, TEXT_FIELD_KWARGS
)

class InvoiceCardWidget(MDCard):
    def __init__(self, bill, on_view_click=None, on_pdf_click=None, on_sync_click=None, **kwargs):
        super().__init__(**kwargs)
        self.bill = bill
        self.orientation = 'vertical'
        self.padding = dp(12)
        self.spacing = dp(6)
        self.size_hint_y = None
        self.md_bg_color = THEME_CARD_BG
        self.radius = [dp(10)]

        b_num = bill.get('Bill Number', 'INV-000')
        c_name = bill.get('Client Name', 'Customer')
        c_phone = bill.get('Client Contact/Email') or bill.get('Client Email', '')
        amt_val = float(bill.get('Amount', 0)) if bill.get('Amount') else 0.0
        created_date = str(bill.get('Created Date', ''))[:10]
        is_synced = bill.get('synced', False)

        # Header Row
        hdr = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(30))
        hdr.add_widget(MDLabel(text=f"{b_num}", font_style="Subtitle1", bold=True, theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
        
        status_text = "🟢 Synced" if is_synced else "🟠 Offline Saved"
        status_color = (0.4, 0.9, 0.5, 1) if is_synced else (1, 0.8, 0.3, 1)
        hdr.add_widget(MDLabel(text=status_text, font_style="Caption", bold=True, halign="right", theme_text_color="Custom", text_color=status_color))
        self.add_widget(hdr)

        # Details Row
        self.add_widget(MDLabel(text=f"Customer: {c_name} • 📞 {c_phone}", font_style="Body2", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN, size_hint_y=None, height=dp(22)))
        self.add_widget(MDLabel(text=f"Date: {created_date} • Amount: ₹{amt_val:,.2f}", font_style="Caption", theme_text_color="Custom", text_color=COLOR_PASTEL_ICE, size_hint_y=None, height=dp(20)))

        # Items Preview / Description
        if bill.get('Description'):
            self.add_widget(MDLabel(text=f"Notes: {bill['Description']}", font_style="Caption", italic=True, theme_text_color="Custom", text_color=COLOR_PASTEL_ICE, size_hint_y=None, height=dp(20)))

        # Action Buttons Row
        actions = MDBoxLayout(orientation='horizontal', spacing=dp(6), size_hint_y=None, height=dp(40))
        
        view_btn = MDRectangleFlatIconButton(
            text="View",
            icon="eye-outline",
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            line_color=COLOR_ROYAL_BLUE,
            icon_color=COLOR_AZURE_BLUE,
            on_release=lambda x: on_view_click(bill) if on_view_click else None
        )
        actions.add_widget(view_btn)

        pdf_btn = MDRectangleFlatIconButton(
            text="Export PDF",
            icon="file-pdf-box",
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            line_color=COLOR_ROYAL_BLUE,
            icon_color=COLOR_AZURE_BLUE,
            on_release=lambda x: on_pdf_click(bill) if on_pdf_click else None
        )
        actions.add_widget(pdf_btn)

        if not is_synced:
            sync_btn = MDRectangleFlatIconButton(
                text="Sync",
                icon="cloud-upload",
                theme_text_color="Custom",
                text_color=(1, 0.8, 0.3, 1),
                line_color=(1, 0.8, 0.3, 0.8),
                icon_color=(1, 0.8, 0.3, 1),
                on_release=lambda x: on_sync_click(bill) if on_sync_click else None
            )
            actions.add_widget(sync_btn)

        self.add_widget(actions)
        self.height = dp(160) + (dp(22) if bill.get('Description') else 0)


class ReviewBillsScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.filter_status = "All"
        self.search_query = ""
        self.dialog = None
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))

        # Title
        main_layout.add_widget(
            MDLabel(
                text="👁️ Review & Search Invoices",
                font_style="H6",
                bold=True,
                theme_text_color="Custom",
                text_color=THEME_TEXT_MAIN,
                size_hint_y=None,
                height=dp(32)
            )
        )

        # Search Bar
        self.search_field = MDTextField(
            text=self.search_query,
            hint_text="Search customer or invoice number...",
            icon_left="magnify",
            size_hint_y=None,
            height=dp(52),
            **TEXT_FIELD_KWARGS
        )
        self.search_field.bind(text=self.on_search_text)
        main_layout.add_widget(self.search_field)

        # Filter Tabs Row
        tabs_box = MDBoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(36))
        for status in ["All", "Offline", "Synced"]:
            btn_color = COLOR_ROYAL_BLUE if self.filter_status == status else (0.2, 0.35, 0.6, 0.5)
            t_btn = MDRaisedButton(
                text=status,
                md_bg_color=btn_color,
                on_release=lambda x, s=status: self.set_filter(s)
            )
            tabs_box.add_widget(t_btn)
        main_layout.add_widget(tabs_box)

        # Cards Scroll View
        scroll = MDScrollView()
        self.cards_container = MDBoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None, padding=[0, 0, 0, dp(24)])
        self.cards_container.bind(minimum_height=self.cards_container.setter('height'))

        self.populate_cards()

        scroll.add_widget(self.cards_container)
        main_layout.add_widget(scroll)

        self.add_widget(main_layout)

    def populate_cards(self):
        self.cards_container.clear_widgets()
        bills = self.db.get_user_bills()

        # Apply search & filter
        if self.filter_status == "Offline":
            bills = [b for b in bills if not b.get('synced', False)]
        elif self.filter_status == "Synced":
            bills = [b for b in bills if b.get('synced', False)]

        if self.search_query:
            q = self.search_query.lower()
            bills = [
                b for b in bills if
                q in b.get('Client Name', '').lower() or
                q in b.get('Bill Number', '').lower() or
                q in b.get('Client Contact/Email', '').lower()
            ]

        if bills:
            for bill in bills:
                card = InvoiceCardWidget(
                    bill=bill,
                    on_view_click=self.view_bill,
                    on_pdf_click=self.export_pdf,
                    on_sync_click=self.sync_single_bill
                )
                self.cards_container.add_widget(card)
        else:
            self.cards_container.add_widget(
                MDLabel(
                    text="📭 No invoices found matching search criteria.",
                    font_style="Subtitle1",
                    theme_text_color="Custom",
                    text_color=(0.75, 0.82, 0.92, 1),
                    halign="center",
                    size_hint_y=None,
                    height=dp(80)
                )
            )

    def on_search_text(self, instance, text):
        self.search_query = text
        self.populate_cards()

    def set_filter(self, status_label):
        self.filter_status = status_label
        self.build_ui()

    def view_bill(self, bill):
        show_invoice_details_dialog(self, bill, on_pdf_export=self.do_generate_pdf)

    def export_pdf(self, bill):
        # Open Preview Modal First
        self.view_bill(bill)

    def do_generate_pdf(self, bill, column_config=None):
        try:
            path = save_pdf_to_file(bill, column_config=column_config)
            self.show_dialog("PDF Exported", f"Invoice PDF generated successfully:\n\n{path}")
        except Exception as e:
            self.show_dialog("Error", f"Failed to export PDF: {e}")

    def sync_single_bill(self, bill):
        def on_complete(res):
            self.db = LocalDB()
            self.build_ui()
        SyncService.sync_in_background(on_complete=on_complete)

    def show_dialog(self, title, text):
        def close(x):
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", md_bg_color=(0.15, 0.39, 0.92, 1), on_release=close)]
        )
        self.dialog.open()

    def on_pre_enter(self, *args):
        self.db = LocalDB()
        self.populate_cards()

