# ui/registration_screen.py
import os
import base64
import hashlib
import re
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDRectangleFlatIconButton, MDRectangleFlatButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivy.metrics import dp

from utils.local_db import LocalDB
from utils.theme import (
    THEME_CARD_BG, THEME_TEXT_MAIN, THEME_TEXT_SUBTITLE,
    THEME_BTN_BG, THEME_BTN_TEXT, COLOR_ROYAL_BLUE, COLOR_AZURE_BLUE, COLOR_ICE_WHITE,
    COLOR_PASTEL_ICE, TEXT_FIELD_KWARGS
)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def validate_email(email):
    pattern = r'^[a-zA-Z0-9_%+-]+(?:\.[a-zA-Z0-9_%+-]+)*@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

class RegistrationScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.dialog = None
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(16), spacing=dp(12))

        # Top Bar
        top_bar = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(48), spacing=dp(8))
        back_btn = MDIconButton(
            icon="arrow-left",
            theme_text_color="Custom",
            text_color=COLOR_ICE_WHITE,
            on_release=self.goto_login
        )
        top_bar.add_widget(back_btn)
        top_bar.add_widget(MDLabel(
            text="📝 Business Registration",
            font_style="H6",
            bold=True,
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN
        ))
        main_layout.add_widget(top_bar)

        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', spacing=dp(14), size_hint_y=None, padding=[dp(4), dp(8), dp(4), dp(32)])
        content.bind(minimum_height=content.setter('height'))

        # Card container for all inputs
        reg_card = MDCard(
            orientation='vertical',
            padding=dp(18),
            spacing=dp(12),
            size_hint_y=None,
            height=dp(840),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(14)]
        )

        reg_card.add_widget(MDLabel(
            text="🏢 Business Profile Information",
            font_style="Subtitle1",
            bold=True,
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            size_hint_y=None,
            height=dp(28)
        ))

        # 1. Business Name
        self.business_name_field = MDTextField(
            hint_text="Business Name *",
            icon_left="domain",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.business_name_field)

        # 2. Subtitle
        self.subtitle_field = MDTextField(
            hint_text="Subtitle (e.g. Specialist in Wooden Furniture)",
            icon_left="text-short",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.subtitle_field)

        # 3. Tagline
        self.tagline_field = MDTextField(
            hint_text="Tagline (e.g. Beds, Wardrobes, Office Tables & ETC)",
            icon_left="format-quote-open",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.tagline_field)

        # 4. Mantra
        self.mantra_field = MDTextField(
            hint_text="Mantra / Top Header (e.g. || Shree Ganeshay Namaha ||)",
            icon_left="format-header-1",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.mantra_field)

        # 5. Owner
        self.owner_field = MDTextField(
            hint_text="Owner / Proprietor Name *",
            icon_left="account-tie-outline",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.owner_field)

        # 6. Number
        self.number_field = MDTextField(
            hint_text="Contact Number(s) *",
            icon_left="phone-classic",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.number_field)

        # 7. Address
        self.address_field = MDTextField(
            hint_text="Business Address *",
            icon_left="map-marker-outline",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.address_field)

        # 8. Logo link or location or path with browse button
        logo_layout = MDBoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(48))
        self.logo_field = MDTextField(
            hint_text="Logo link or location or path",
            icon_left="image-filter-center-focus",
            size_hint_x=0.7,
            **TEXT_FIELD_KWARGS
        )
        logo_browse_btn = MDRectangleFlatIconButton(
            text="Pick Logo",
            icon="file-image-outline",
            size_hint_x=0.3,
            size_hint_y=None,
            height=dp(44),
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            icon_color=COLOR_AZURE_BLUE,
            line_color=COLOR_AZURE_BLUE,
            on_release=self.open_logo_chooser
        )
        logo_layout.add_widget(self.logo_field)
        logo_layout.add_widget(logo_browse_btn)
        reg_card.add_widget(logo_layout)

        # 9. Email
        self.email_field = MDTextField(
            hint_text="Email Address *",
            icon_left="email-outline",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.email_field)

        # 10. Password
        self.password_field = MDTextField(
            hint_text="Password * (Min 6 characters)",
            password=True,
            icon_left="lock-outline",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.password_field)

        # 11. Confirm Password
        self.confirm_password_field = MDTextField(
            hint_text="Confirm Password *",
            password=True,
            icon_left="lock-check-outline",
            **TEXT_FIELD_KWARGS
        )
        reg_card.add_widget(self.confirm_password_field)

        submit_btn = MDRaisedButton(
            text="✅ REGISTER & CREATE ACCOUNT",
            font_style="Button",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(50),
            md_bg_color=THEME_BTN_BG,
            on_release=self.on_register_submit
        )
        reg_card.add_widget(submit_btn)

        content.add_widget(reg_card)

        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        self.add_widget(main_layout)

    def on_register_submit(self, instance):
        bname = self.business_name_field.text.strip()
        subtitle = self.subtitle_field.text.strip()
        tagline = self.tagline_field.text.strip()
        mantra = self.mantra_field.text.strip()
        owner = self.owner_field.text.strip()
        number = self.number_field.text.strip()
        address = self.address_field.text.strip()
        logo_path = self.logo_field.text.strip()
        email = self.email_field.text.strip().lower()
        password = self.password_field.text.strip()
        confirm_password = self.confirm_password_field.text.strip()

        # Validation
        if not email or not password or not confirm_password or not bname or not owner or not number or not address:
            self.show_dialog("Registration Error", "Please fill in all required fields marked with *")
            return

        if not validate_email(email):
            self.show_dialog("Registration Error", "Please enter a valid email address.")
            return

        if len(password) < 6:
            self.show_dialog("Registration Error", "Password must be at least 6 characters long.")
            return

        if password != confirm_password:
            self.show_dialog("Registration Error", "Password and Confirm Password do not match.")
            return

        self.db = LocalDB()
        if self.db.user_exists(email):
            self.show_dialog("Account Exists", "An account with this email already exists. Please login instead.")
            return

        p_hash = hash_password(password)
        success = self.db.add_user(
            email=email,
            password_hash=p_hash,
            business_name=bname,
            subtitle=subtitle,
            tagline=tagline,
            mantra=mantra,
            owner=owner,
            number=number,
            address=address,
            logo_path=logo_path,
            full_name=owner
        )

        if success:
            self.db.set_active_user(email)
            app = MDApp.get_running_app()
            app.current_user = self.db.get_user(email)
            if hasattr(app, 'users_screen') and app.users_screen:
                app.users_screen.load_user_data(email)
            
            # Fetch invoices from sheet for registered user email
            from utils.sync_service import SyncService
            SyncService.sync_in_background()
            
            def goto_app(x):
                if self.dialog:
                    self.dialog.dismiss()
                app.root.current = 'main_tabs'

            self.dialog = MDDialog(
                title="Registration Successful",
                text="🎉 Your account and business profile have been created successfully!",
                buttons=[MDRaisedButton(text="Continue to App", md_bg_color=THEME_BTN_BG, on_release=goto_app)]
            )
            self.dialog.open()
        else:
            self.show_dialog("Registration Error", "Failed to save registration data. Please try again.")

    def goto_login(self, instance):
        app = MDApp.get_running_app()
        app.root.current = 'login'

    def open_logo_chooser(self, instance):
        content = MDBoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
        file_chooser = FileChooserIconView(
            path=os.path.expanduser("~"),
            filters=["*.png", "*.jpg", "*.jpeg", "*.webp", "*.bmp", "*.ico"]
        )
        content.add_widget(file_chooser)
        
        btn_box = MDBoxLayout(orientation='horizontal', size_hint_y=None, height=dp(48), spacing=dp(10))
        popup = Popup(title="Select Logo Image File", content=content, size_hint=(0.9, 0.85))
        
        def select_file(x):
            if file_chooser.selection:
                selected_path = file_chooser.selection[0]
                self.logo_field.text = selected_path
            popup.dismiss()
            
        def cancel_file(x):
            popup.dismiss()
            
        btn_box.add_widget(MDRectangleFlatIconButton(text="Cancel", icon="close", on_release=cancel_file))
        btn_box.add_widget(MDRaisedButton(text="Select Logo", md_bg_color=THEME_BTN_BG, on_release=select_file))
        content.add_widget(btn_box)
        popup.open()

    def show_dialog(self, title, text):
        def close(x):
            if self.dialog:
                self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            buttons=[MDRaisedButton(text="OK", md_bg_color=THEME_BTN_BG, on_release=close)]
        )
        self.dialog.open()
