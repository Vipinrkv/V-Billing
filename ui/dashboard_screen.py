# ui/dashboard_screen.py
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.gridlayout import MDGridLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel, MDIcon
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDRectangleFlatIconButton
from kivymd.uix.list import MDList, TwoLineAvatarIconListItem, IconLeftWidget, IconRightWidget
from kivy.metrics import dp

from utils.local_db import LocalDB
from utils.sync_service import SyncService
from utils.billing import save_pdf_to_file
from utils.invoice_viewer import show_invoice_details_dialog
from utils.theme import (
    THEME_CARD_BG, THEME_TEXT_MAIN, THEME_TEXT_SUBTITLE, THEME_TEXT_CAPTION,
    COLOR_ROYAL_BLUE, COLOR_COBALT_BLUE, COLOR_AZURE_BLUE, COLOR_ICE_WHITE, COLOR_SKY_BLUE, COLOR_PASTEL_ICE
)

class RecentInvoiceItemWidget(MDCard):
    def __init__(self, bill, on_click=None, **kwargs):
        super().__init__(**kwargs)
        self.bill = bill
        self.orientation = 'horizontal'
        self.padding = dp(10)
        self.spacing = dp(8)
        self.size_hint_y = None
        self.height = dp(64)
        self.md_bg_color = (0.13, 0.28, 0.52, 0.95)
        self.radius = [dp(10)]
        self.ripple_behavior = True

        b_num = bill.get('Bill Number', 'INV-000')
        c_name = bill.get('Client Name', 'Customer')
        amt_val = float(bill.get('Amount', 0)) if bill.get('Amount') else 0.0
        is_synced = bill.get('synced', False)

        icon_name = "cloud-check-outline" if is_synced else "harddisk"
        icon_color = (0.4, 0.9, 0.5, 1) if is_synced else (1, 0.8, 0.3, 1)
        
        icon_box = MDBoxLayout(orientation='vertical', size_hint_x=None, width=dp(26))
        icon_box.add_widget(MDIcon(icon=icon_name, theme_text_color="Custom", text_color=icon_color))
        
        details = MDBoxLayout(orientation='vertical', spacing=dp(2))
        lbl_bnum = MDLabel(text=b_num, font_style="Subtitle2", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN)
        lbl_cname = MDLabel(text=c_name, font_style="Caption", theme_text_color="Custom", text_color=COLOR_PASTEL_ICE)
        details.add_widget(lbl_bnum)
        details.add_widget(lbl_cname)

        right_box = MDBoxLayout(orientation='vertical', spacing=dp(2), size_hint_x=None, width=dp(80))
        lbl_amt = MDLabel(text=f"₹{amt_val:,.0f}", font_style="Subtitle2", bold=True, halign="right", theme_text_color="Custom", text_color=COLOR_AZURE_BLUE)
        status_str = "Synced" if is_synced else "Offline"
        lbl_status = MDLabel(text=status_str, font_style="Caption", bold=True, halign="right", theme_text_color="Custom", text_color=icon_color)
        right_box.add_widget(lbl_amt)
        right_box.add_widget(lbl_status)

        view_btn = MDIconButton(
            icon="eye-outline",
            theme_icon_color="Custom",
            icon_color=COLOR_AZURE_BLUE,
            size_hint_x=None,
            width=dp(36),
            on_release=lambda x: on_click(bill) if on_click else None
        )

        self.add_widget(icon_box)
        self.add_widget(details)
        self.add_widget(right_box)
        self.add_widget(view_btn)


class DashboardScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()
        
        main_layout = MDBoxLayout(orientation='vertical', padding=dp(12), spacing=dp(12))

        # Header Box with User Navy Theme (#2C5EAD)
        header_card = MDCard(
            orientation='vertical',
            padding=dp(14),
            spacing=dp(6),
            size_hint_y=None,
            height=dp(135),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(14)]
        )
        
        title_box = MDBoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(34))
        title_icon = MDIcon(icon="domain", theme_text_color="Custom", text_color=COLOR_ICE_WHITE, size_hint_x=None, width=dp(28))
        header_title = MDLabel(
            text="Vishwakarma Enterprises",
            font_style="H6",
            bold=True,
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN
        )
        title_box.add_widget(title_icon)
        title_box.add_widget(header_title)

        header_sub = MDLabel(
            text="Billing & Invoice Portal • Offline-First",
            font_style="Subtitle2",
            theme_text_color="Custom",
            text_color=COLOR_ICE_WHITE,
            size_hint_y=None,
            height=dp(22)
        )
        header_prop = MDLabel(
            text="Proprietor: Ramkishor Vishwakarma • 📞 9096656918",
            font_style="Caption",
            bold=True,
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            size_hint_y=None,
            height=dp(22)
        )
        
        header_card.add_widget(title_box)
        header_card.add_widget(header_sub)
        header_card.add_widget(header_prop)
        main_layout.add_widget(header_card)

        # Scrollable Content Area
        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', spacing=dp(14), size_hint_y=None, padding=[0, dp(4), 0, dp(16)])
        content.bind(minimum_height=content.setter('height'))

        # Metrics Grid (3 Cards) - Spaced for Mobile Display with Visual Icons
        metrics_grid = MDGridLayout(cols=3, spacing=dp(8), size_hint_y=None, height=dp(110))
        
        bills = self.db.get_user_bills()
        total_count = len(bills)
        total_amount = sum([float(b.get('Amount', 0)) for b in bills if b.get('Amount')])
        unsynced_count = len([b for b in bills if not b.get('synced', False)])

        # Metric Card 1: Total Invoices
        c1 = MDCard(orientation='vertical', padding=dp(8), md_bg_color=THEME_CARD_BG, radius=[dp(12)])
        c1_top = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(24))
        c1_top.add_widget(MDLabel(text="BILLS", font_style="Caption", bold=True, theme_text_color="Custom", text_color=COLOR_SKY_BLUE))
        c1_top.add_widget(MDIcon(icon="receipt-text-outline", theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
        c1.add_widget(c1_top)
        c1.add_widget(MDLabel(text=str(total_count), font_style="H5", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN))
        metrics_grid.add_widget(c1)

        # Metric Card 2: Revenue
        c2 = MDCard(orientation='vertical', padding=dp(8), md_bg_color=THEME_CARD_BG, radius=[dp(12)])
        c2_top = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(24))
        c2_top.add_widget(MDLabel(text="TOTAL", font_style="Caption", bold=True, theme_text_color="Custom", text_color=COLOR_SKY_BLUE))
        c2_top.add_widget(MDIcon(icon="cash-multiple", theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
        c2.add_widget(c2_top)
        c2.add_widget(MDLabel(text=f"₹{total_amount:,.0f}", font_style="Subtitle1", bold=True, theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
        metrics_grid.add_widget(c2)

        # Metric Card 3: Sync Status
        c3 = MDCard(orientation='vertical', padding=dp(8), md_bg_color=THEME_CARD_BG, radius=[dp(12)])
        c3_top = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(24))
        c3_top.add_widget(MDLabel(text="SYNC", font_style="Caption", bold=True, theme_text_color="Custom", text_color=COLOR_SKY_BLUE))
        c3_top.add_widget(MDIcon(icon="cloud-sync-outline", theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
        c3.add_widget(c3_top)
        sync_text = f"{unsynced_count} Offline" if unsynced_count > 0 else "Synced"
        sync_color = (1, 0.8, 0.3, 1) if unsynced_count > 0 else (0.4, 0.9, 0.5, 1)
        c3.add_widget(MDLabel(text=sync_text, font_style="Caption", bold=True, theme_text_color="Custom", text_color=sync_color))
        metrics_grid.add_widget(c3)

        content.add_widget(metrics_grid)

        # Quick Actions Row
        actions_box = MDBoxLayout(orientation='horizontal', spacing=dp(10), size_hint_y=None, height=dp(48))
        
        sync_btn = MDRectangleFlatIconButton(
            text=f"Sync Cloud ({unsynced_count} Pending)",
            icon="cloud-upload-outline",
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            line_color=COLOR_ROYAL_BLUE,
            icon_color=COLOR_AZURE_BLUE,
            on_release=self.trigger_sync
        )
        actions_box.add_widget(sync_btn)

        content.add_widget(actions_box)

        # Recent Invoices Section Header
        recent_hdr = MDLabel(
            text="📋 Recent Invoices",
            font_style="Subtitle1",
            bold=True,
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            size_hint_y=None,
            height=dp(30)
        )
        content.add_widget(recent_hdr)

        # Recent Invoices List Container
        invoices_container = MDBoxLayout(orientation='vertical', spacing=dp(8), size_hint_y=None)
        invoices_container.bind(minimum_height=invoices_container.setter('height'))
        
        if bills:
            for bill in bills[:7]:
                invoices_container.add_widget(RecentInvoiceItemWidget(bill, on_click=self.view_invoice))
        else:
            empty_card = MDCard(orientation='vertical', padding=dp(14), md_bg_color=THEME_CARD_BG, radius=[dp(10)], size_hint_y=None, height=dp(70))
            empty_card.add_widget(MDLabel(text="No invoices created yet", font_style="Subtitle2", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN))
            empty_card.add_widget(MDLabel(text="Create your first bill from the Create Bill tab", font_style="Caption", theme_text_color="Custom", text_color=COLOR_PASTEL_ICE))
            invoices_container.add_widget(empty_card)
            
        content.add_widget(invoices_container)

        scroll.add_widget(content)
        main_layout.add_widget(scroll)

        self.add_widget(main_layout)

    def view_invoice(self, bill):
        show_invoice_details_dialog(self, bill, on_pdf_export=self.do_export_pdf)

    def export_pdf(self, bill):
        self.view_invoice(bill)

    def do_export_pdf(self, bill, column_config=None):
        try:
            filepath = save_pdf_to_file(bill, column_config=column_config)
            b_num = bill.get('Bill Number', 'Invoice')
            self.show_dialog("PDF Exported", f"Successfully exported PDF for {b_num}.\n\nSaved at:\n{filepath}")
        except Exception as e:
            self.show_dialog("PDF Export Error", f"Could not export PDF: {e}")

    def show_dialog(self, title, text):
        from kivymd.uix.button import MDRaisedButton
        from kivymd.uix.dialog import MDDialog
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[
                MDRaisedButton(text="OK", md_bg_color=COLOR_ROYAL_BLUE, on_release=lambda x: self.dialog.dismiss())
            ]
        )
        self.dialog.open()

    def trigger_sync(self, instance):
        def on_complete(res):
            self.build_ui()
        SyncService.sync_in_background(on_complete=on_complete)

    def on_pre_enter(self, *args):
        self.db = LocalDB()
        self.build_ui()

