# ui/users_screen.py
import os
import hashlib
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

class UsersScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.dialog = None
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))

        # Title Header
        main_layout.add_widget(
            MDLabel(
                text="👤 Users & Account Profile",
                font_style="H6",
                bold=True,
                theme_text_color="Custom",
                text_color=THEME_TEXT_MAIN,
                size_hint_y=None,
                height=dp(32)
            )
        )

        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', spacing=dp(14), size_hint_y=None, padding=[dp(0), dp(0), dp(0), dp(32)])
        content.bind(minimum_height=content.setter('height'))

        # Fetch current user or default local settings data
        app = MDApp.get_running_app()
        current_email = getattr(app, 'current_user', {}).get('email') if getattr(app, 'current_user', None) else None
        
        user_data = {}
        if current_email:
            user_data = self.db.get_user(current_email) or {}

        settings = self.db.get_settings()

        # Business Profile Form Card
        profile_card = MDCard(
            orientation='vertical',
            padding=dp(16),
            spacing=dp(12),
            size_hint_y=None,
            height=dp(860),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(12)]
        )

        profile_card.add_widget(MDLabel(
            text="📑 Registered User & Business Profile",
            font_style="Subtitle1",
            bold=True,
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            size_hint_y=None,
            height=dp(28)
        ))

        # 1. Business Name
        bname_val = user_data.get('business_name') or settings.get('business_name', '')
        self.bname_field = MDTextField(
            text=bname_val,
            hint_text="Business Name",
            icon_left="domain",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.bname_field)

        # 2. Subtitle
        sub_val = user_data.get('subtitle') or settings.get('business_subtitle', '')
        self.subtitle_field = MDTextField(
            text=sub_val,
            hint_text="Subtitle",
            icon_left="text-short",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.subtitle_field)

        # 3. Tagline
        tag_val = user_data.get('tagline') or settings.get('tagline1', '')
        self.tagline_field = MDTextField(
            text=tag_val,
            hint_text="Tagline",
            icon_left="format-quote-open",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.tagline_field)

        # 4. Mantra
        mantra_val = user_data.get('mantra') or settings.get('top_mantra', '')
        self.mantra_field = MDTextField(
            text=mantra_val,
            hint_text="Mantra",
            icon_left="format-header-1",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.mantra_field)

        # 5. Owner
        owner_val = user_data.get('owner') or settings.get('proprietor', '')
        self.owner_field = MDTextField(
            text=owner_val,
            hint_text="Owner / Proprietor",
            icon_left="account-tie-outline",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.owner_field)

        # 6. Number
        num_val = user_data.get('number') or settings.get('contacts', '')
        self.number_field = MDTextField(
            text=num_val,
            hint_text="Contact Number",
            icon_left="phone-classic",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.number_field)

        # 7. Address
        addr_val = user_data.get('address') or settings.get('address', '')
        self.address_field = MDTextField(
            text=addr_val,
            hint_text="Address",
            icon_left="map-marker-outline",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.address_field)

        # 8. Logo link or location or path
        logo_val = user_data.get('logo_path') or settings.get('logo_url', '')
        logo_layout = MDBoxLayout(orientation='horizontal', spacing=dp(8), size_hint_y=None, height=dp(48))
        self.logo_field = MDTextField(
            text=logo_val,
            hint_text="Logo link or location or path",
            icon_left="image-filter-center-focus",
            size_hint_x=0.7,
            **TEXT_FIELD_KWARGS
        )
        logo_btn = MDRectangleFlatIconButton(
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
        logo_layout.add_widget(logo_btn)
        profile_card.add_widget(logo_layout)

        # 9. Email
        email_val = user_data.get('email') or settings.get('user_email', 'admin@v-billings.com')
        self.email_field = MDTextField(
            text=email_val,
            hint_text="Email Address",
            icon_left="email-outline",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.email_field)

        # 10. Password & 11. Confirm Password (for changing password)
        self.password_field = MDTextField(
            hint_text="New Password (leave blank to keep current)",
            password=True,
            icon_left="lock-outline",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.password_field)

        self.confirm_password_field = MDTextField(
            hint_text="Confirm New Password",
            password=True,
            icon_left="lock-check-outline",
            **TEXT_FIELD_KWARGS
        )
        profile_card.add_widget(self.confirm_password_field)

        save_btn = MDRaisedButton(
            text="💾 SAVE & UPDATE USER PROFILE",
            font_style="Button",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(48),
            md_bg_color=THEME_BTN_BG,
            on_release=self.save_user_profile
        )
        profile_card.add_widget(save_btn)

        content.add_widget(profile_card)

        # Registered Users List Summary Card
        all_users = self.db.load_data().get("users", {})
        users_count = len(all_users)
        
        users_summary_card = MDCard(
            orientation='vertical',
            padding=dp(14),
            spacing=dp(8),
            size_hint_y=None,
            height=dp(130),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(12)]
        )
        users_summary_card.add_widget(MDLabel(
            text="👥 Registered Accounts Overview",
            font_style="Subtitle2",
            bold=True,
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE
        ))
        
        users_summary_card.add_widget(MDLabel(
            text=f"Total Registered Users: {users_count}",
            font_style="Body2",
            bold=True,
            theme_text_color="Custom",
            text_color=THEME_TEXT_MAIN
        ))

        current_name = user_data.get('owner') or user_data.get('business_name') or "Guest / Admin"
        users_summary_card.add_widget(MDLabel(
            text=f"Active Session: {current_email or 'Guest Mode'} ({current_name})",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=COLOR_PASTEL_ICE
        ))
        content.add_widget(users_summary_card)

        # Account Actions (Logout / Switch User)
        logout_btn = MDRectangleFlatIconButton(
            text="🚪 Logout & Switch User Account",
            icon="logout-variant",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(46),
            theme_text_color="Custom",
            text_color=(1, 0.4, 0.4, 1),
            icon_color=(1, 0.4, 0.4, 1),
            line_color=(0.8, 0.3, 0.3, 0.8),
            on_release=self.logout_user
        )
        content.add_widget(logout_btn)

        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        self.add_widget(main_layout)

    def load_user_data(self, email):
        self.db = LocalDB()
        self.build_ui()

    def save_user_profile(self, instance):
        email = self.email_field.text.strip().lower()
        if not email:
            self.show_dialog("Error", "Email address cannot be empty.")
            return

        password = self.password_field.text.strip()
        confirm_password = self.confirm_password_field.text.strip()
        p_hash = None

        if password:
            if len(password) < 6:
                self.show_dialog("Error", "Password must be at least 6 characters.")
                return
            if password != confirm_password:
                self.show_dialog("Error", "New Password and Confirm Password do not match.")
                return
            p_hash = hash_password(password)

        profile_dict = {
            "business_name": self.bname_field.text.strip(),
            "subtitle": self.subtitle_field.text.strip(),
            "tagline": self.tagline_field.text.strip(),
            "mantra": self.mantra_field.text.strip(),
            "owner": self.owner_field.text.strip(),
            "number": self.number_field.text.strip(),
            "address": self.address_field.text.strip(),
            "logo_path": self.logo_field.text.strip(),
            "full_name": self.owner_field.text.strip()
        }
        if p_hash:
            profile_dict["password_hash"] = p_hash

        if self.db.user_exists(email):
            self.db.update_user_profile(email, profile_dict)
        else:
            self.db.add_user(
                email=email,
                password_hash=p_hash or hash_password("123456"),
                **profile_dict
            )

        app = MDApp.get_running_app()
        app.current_user = self.db.get_user(email)
        self.build_ui()
        self.show_dialog("Profile Updated", "User profile and invoice branding updated successfully!")

    def logout_user(self, instance):
        self.db.clear_active_user()
        app = MDApp.get_running_app()
        app.current_user = None
        app.root.current = 'splash'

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

    def on_pre_enter(self, *args):
        self.db = LocalDB()
        self.build_ui()
