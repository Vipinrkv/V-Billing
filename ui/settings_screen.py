import os
import base64
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDRectangleFlatIconButton
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp

from utils.local_db import LocalDB
from utils.sync_service import SyncService
from utils.db_factory import get_db_mode, is_google_configured
from utils.theme import (
    THEME_CARD_BG, THEME_TEXT_MAIN, THEME_TEXT_SUBTITLE,
    THEME_BTN_BG, THEME_BTN_TEXT, COLOR_ROYAL_BLUE, COLOR_AZURE_BLUE, COLOR_PASTEL_ICE, TEXT_FIELD_KWARGS
)

class SettingsScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.dialog = None
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))

        # Title
        main_layout.add_widget(
            MDLabel(
                text="⚙️ Settings & Storage Management",
                font_style="H6",
                bold=True,
                theme_text_color="Custom",
                text_color=THEME_TEXT_MAIN,
                size_hint_y=None,
                height=dp(32)
            )
        )

        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', spacing=dp(12), size_hint_y=None, padding=[0, 0, 0, dp(24)])
        content.bind(minimum_height=content.setter('height'))

        # DB Connection Status Card
        db_mode_str = get_db_mode()
        google_ready = is_google_configured()

        status_card = MDCard(
            orientation='vertical',
            padding=dp(12),
            spacing=dp(4),
            size_hint_y=None,
            height=dp(110),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(10)]
        )
        status_card.add_widget(MDLabel(text="🔌 System Storage Mode", font_style="Subtitle2", bold=True, theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))
        status_card.add_widget(MDLabel(text=f"Primary Storage: {db_mode_str}", font_style="Body2", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN))
        
        cloud_str = "🟢 Google Credentials Found (Cloud Sync Active)" if google_ready else "🟠 Offline Local Only (No credentials.json)"
        cloud_color = (0.4, 0.9, 0.5, 1) if google_ready else (1, 0.8, 0.3, 1)
        status_card.add_widget(MDLabel(text=cloud_str, font_style="Caption", bold=True, theme_text_color="Custom", text_color=cloud_color))
        
        content.add_widget(status_card)

        # Sync Action Card
        unsynced_count = len(self.db.get_unsynced_bills())
        sync_card = MDCard(
            orientation='vertical',
            padding=dp(12),
            spacing=dp(8),
            size_hint_y=None,
            height=dp(115),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(10)]
        )
        sync_card.add_widget(MDLabel(text="☁️ Cloud Synchronization", font_style="Subtitle2", bold=True, theme_text_color="Custom", text_color=THEME_TEXT_MAIN))
        sync_card.add_widget(MDLabel(text=f"Unsynced Invoices in Queue: {unsynced_count}", font_style="Caption", theme_text_color="Custom", text_color=COLOR_PASTEL_ICE))
        
        sync_btn = MDRectangleFlatIconButton(
            text="Sync All Unsynced Bills Now",
            icon="cloud-upload",
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN,
            line_color=COLOR_ROYAL_BLUE,
            icon_color=COLOR_AZURE_BLUE,
            on_release=self.manual_sync
        )
        sync_card.add_widget(sync_btn)
        content.add_widget(sync_card)

        # Official Invoice Header Config Form
        settings_card = MDCard(
            orientation='vertical',
            padding=dp(14),
            spacing=dp(14),
            size_hint_y=None,
            height=dp(860),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(10)]
        )
        settings_card.add_widget(MDLabel(text="🧾 Official Business Branding & Header", font_style="Subtitle1", bold=True, theme_text_color="Custom", text_color=COLOR_AZURE_BLUE))

        cfg = self.db.get_settings()

        self.bname_field = MDTextField(text=cfg.get("business_name", "Vishwakarma Enterprises"), hint_text="Business / Enterprise Name", icon_left="domain", **TEXT_FIELD_KWARGS)
        self.bsub_field = MDTextField(text=cfg.get("business_subtitle", "Specialist in : Wooden Furnitures"), hint_text="Business Description / Subtitle", icon_left="text-short", **TEXT_FIELD_KWARGS)
        
        # Logo File upload row
        logo_layout = MDBoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(48))
        self.logo_url_field = MDTextField(text=cfg.get("logo_url", ""), hint_text="Logo File (Base64 / Path)", icon_left="image-filter-center-focus", size_hint_x=0.7, **TEXT_FIELD_KWARGS)
        logo_choose_btn = MDRectangleFlatIconButton(
            text="Upload File",
            icon="file-upload-outline",
            size_hint_x=0.3,
            size_hint_y=None,
            height=dp(44),
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            icon_color=COLOR_AZURE_BLUE,
            line_color=COLOR_AZURE_BLUE,
            on_release=self.open_logo_file_chooser
        )
        logo_layout.add_widget(self.logo_url_field)
        logo_layout.add_widget(logo_choose_btn)

        self.top_mantra_field = MDTextField(text=cfg.get("top_mantra", ""), hint_text="Top Header / Mantra", icon_left="format-header-1", **TEXT_FIELD_KWARGS)
        self.proprietor_field = MDTextField(text=cfg.get("proprietor", ""), hint_text="Proprietor Name(s)", icon_left="account-tie-outline", **TEXT_FIELD_KWARGS)
        self.contacts_field = MDTextField(text=cfg.get("contacts", ""), hint_text="Contact Numbers", icon_left="phone-classic", **TEXT_FIELD_KWARGS)
        self.tagline1_field = MDTextField(text=cfg.get("tagline1", ""), hint_text="Tagline 1", icon_left="format-quote-open", **TEXT_FIELD_KWARGS)
        self.tagline2_field = MDTextField(text=cfg.get("tagline2", ""), hint_text="Tagline 2", icon_left="format-quote-close", **TEXT_FIELD_KWARGS)
        self.address_field = MDTextField(text=cfg.get("address", ""), hint_text="Business Address", icon_left="map-marker-outline", **TEXT_FIELD_KWARGS)
        
        # Google Sheet Sync Settings
        self.user_email_field = MDTextField(text=cfg.get("user_email", "info@vishwakarmaenterprises.com"), hint_text="User Account Email (For Syncing Data)", icon_left="email-outline", **TEXT_FIELD_KWARGS)
        self.sheet_url_field = MDTextField(text=cfg.get("sheet_url", ""), hint_text="Google Apps Script Web App URL", icon_left="link-variant", **TEXT_FIELD_KWARGS)
        self.sheet_id_field = MDTextField(text=cfg.get("sheet_id", ""), hint_text="Google Sheet ID (Optional)", icon_left="file-spreadsheet", **TEXT_FIELD_KWARGS)

        settings_card.add_widget(self.bname_field)
        settings_card.add_widget(self.bsub_field)
        settings_card.add_widget(logo_layout)
        settings_card.add_widget(self.top_mantra_field)
        settings_card.add_widget(self.proprietor_field)
        settings_card.add_widget(self.contacts_field)
        settings_card.add_widget(self.tagline1_field)
        settings_card.add_widget(self.tagline2_field)
        settings_card.add_widget(self.address_field)
        settings_card.add_widget(self.user_email_field)
        settings_card.add_widget(self.sheet_url_field)
        settings_card.add_widget(self.sheet_id_field)

        save_cfg_btn = MDRaisedButton(
            text="💾 Save Branding & Cloud Settings",
            size_hint_y=None,
            height=dp(48),
            md_bg_color=THEME_BTN_BG,
            on_release=self.save_header_settings
        )
        settings_card.add_widget(save_cfg_btn)

        content.add_widget(settings_card)

        # Database Repair Card
        repair_btn = MDRectangleFlatIconButton(
            text="🛠️ Verify / Repair Local Storage",
            icon="database-refresh",
            theme_text_color="Custom",
            text_color=(1, 1, 1, 1),
            line_color=(0.3, 0.35, 0.45, 0.8),
            icon_color=(0.75, 0.82, 0.92, 1),
            on_release=self.repair_database
        )
        content.add_widget(repair_btn)

        scroll.add_widget(content)
        main_layout.add_widget(scroll)

        self.add_widget(main_layout)

    def save_header_settings(self, instance):
        new_settings = {
            "business_name": self.bname_field.text.strip(),
            "business_subtitle": self.bsub_field.text.strip(),
            "logo_url": self.logo_url_field.text.strip(),
            "top_mantra": self.top_mantra_field.text.strip(),
            "proprietor": self.proprietor_field.text.strip(),
            "contacts": self.contacts_field.text.strip(),
            "tagline1": self.tagline1_field.text.strip(),
            "tagline2": self.tagline2_field.text.strip(),
            "address": self.address_field.text.strip(),
            "user_email": self.user_email_field.text.strip() or "info@vishwakarmaenterprises.com",
            "sheet_url": self.sheet_url_field.text.strip(),
            "sheet_id": self.sheet_id_field.text.strip()
        }
        self.db.save_settings(new_settings)
        self.show_dialog("Settings Saved", "Business branding and cloud sync details updated successfully!")

    def manual_sync(self, instance):
        def on_complete(res):
            msg = res.get("message", "Sync completed.")
            self.db = LocalDB()
            self.build_ui()
            self.show_dialog("Cloud Sync Result", msg)

        SyncService.sync_in_background(on_complete=on_complete)

    def repair_database(self, instance):
        self.db.recreate_tables()
        self.build_ui()
        self.show_dialog("Local Storage Verified", "Local data files and structure verified successfully.")

    def show_dialog(self, title, text):
        def close(x):
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", md_bg_color=(0.15, 0.39, 0.92, 1), on_release=close)]
        )
        self.dialog.open()

    def open_logo_file_chooser(self, instance):
        content = MDBoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
        file_chooser = FileChooserIconView(
            path=os.path.expanduser("~"),
            filters=["*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp", "*.ico"]
        )
        content.add_widget(file_chooser)
        
        btn_box = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(48), spacing=dp(10))
        
        popup = Popup(
            title="Select Logo Image File",
            content=content,
            size_hint=(0.9, 0.85)
        )
        
        def select_file(x):
            if file_chooser.selection:
                selected_path = file_chooser.selection[0]
                try:
                    with open(selected_path, "rb") as f:
                        data_bytes = f.read()
                        encoded = base64.b64encode(data_bytes).decode("utf-8")
                    ext = os.path.splitext(selected_path)[1].lower().replace('.', '')
                    if ext == 'jpg': ext = 'jpeg'
                    b64_url = f"data:image/{ext};base64,{encoded}"
                    self.logo_url_field.text = b64_url
                    
                    # Copy to local assets/logo.png as default local asset fallback
                    os.makedirs("assets", exist_ok=True)
                    with open(os.path.join("assets", "logo.png"), "wb") as out_f:
                        out_f.write(data_bytes)
                        
                    self.show_dialog("Logo Updated", f"Logo file loaded: {os.path.basename(selected_path)}")
                except Exception as e:
                    self.show_dialog("Error", f"Failed to load image file: {e}")
            popup.dismiss()
            
        def cancel_file(x):
            popup.dismiss()
            
        cancel_btn = MDRectangleFlatIconButton(text="Cancel", icon="close", on_release=cancel_file)
        select_btn = MDRaisedButton(text="Select Logo", md_bg_color=THEME_BTN_BG, on_release=select_file)
        btn_box.add_widget(cancel_btn)
        btn_box.add_widget(select_btn)
        content.add_widget(btn_box)
        
        popup.open()

    def on_pre_enter(self, *args):
        self.db = LocalDB()
        self.build_ui()


