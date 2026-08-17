# ui/login_screen.py
import hashlib
import re
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDRectangleFlatButton, MDIconButton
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

class LoginScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = LocalDB()
        self.dialog = None
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(16), spacing=dp(12))

        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', spacing=dp(16), size_hint_y=None, padding=[dp(8), dp(16), dp(8), dp(24)])
        content.bind(minimum_height=content.setter('height'))

        # Header Card
        header_card = MDCard(
            orientation='vertical',
            padding=dp(20),
            spacing=dp(8),
            size_hint_y=None,
            height=dp(140),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(14)]
        )
        
        header_card.add_widget(MDIconButton(
            icon="account-lock-outline",
            icon_size="40sp",
            pos_hint={'center_x': 0.5},
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE
        ))
        
        header_card.add_widget(MDLabel(
            text="Welcome Back to V-Billings",
            font_style="H6",
            bold=True,
            halign="center",
            theme_text_color="Custom",
            text_color=COLOR_ICE_WHITE
        ))
        content.add_widget(header_card)

        # Login Form Card
        form_card = MDCard(
            orientation='vertical',
            padding=dp(20),
            spacing=dp(14),
            size_hint_y=None,
            height=dp(310),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(14)]
        )

        form_card.add_widget(MDLabel(
            text="🔓 Account Credentials",
            font_style="Subtitle1",
            bold=True,
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            size_hint_y=None,
            height=dp(28)
        ))

        self.email_field = MDTextField(
            hint_text="Email Address",
            icon_left="email-outline",
            **TEXT_FIELD_KWARGS
        )
        form_card.add_widget(self.email_field)

        self.password_field = MDTextField(
            hint_text="Password",
            password=True,
            icon_left="lock-outline",
            **TEXT_FIELD_KWARGS
        )
        form_card.add_widget(self.password_field)

        login_btn = MDRaisedButton(
            text="🔓 LOGIN TO ACCOUNT",
            font_style="Button",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(48),
            md_bg_color=THEME_BTN_BG,
            on_release=self.on_login_submit
        )
        form_card.add_widget(login_btn)

        content.add_widget(form_card)

        # Secondary Links Container
        links_box = MDBoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=None, height=dp(110))

        register_btn = MDRectangleFlatButton(
            text="📝 Don't have an account? Register Now",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(44),
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            line_color=COLOR_ROYAL_BLUE,
            on_release=self.goto_register
        )
        links_box.add_widget(register_btn)

        guest_btn = MDRectangleFlatButton(
            text="⏭️ Skip to Main App (Demo Mode)",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(44),
            theme_text_color="Custom",
            text_color=COLOR_PASTEL_ICE,
            line_color=(0.4, 0.5, 0.6, 0.8),
            on_release=self.goto_guest
        )
        links_box.add_widget(guest_btn)

        content.add_widget(links_box)

        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        self.add_widget(main_layout)

    def on_login_submit(self, instance):
        email = self.email_field.text.strip().lower()
        password = self.password_field.text.strip()

        if not email or not password:
            self.show_dialog("Login Error", "Please enter both Email and Password.")
            return

        if not validate_email(email):
            self.show_dialog("Login Error", "Please enter a valid email address.")
            return

        self.db = LocalDB()
        user = self.db.get_user(email)
        
        if not user:
            self.show_dialog("Account Not Found", "No account registered with this email. Please register first.")
            return

        p_hash = hash_password(password)
        if user.get("password_hash") != p_hash:
            self.show_dialog("Login Failed", "Incorrect password. Please check your password and try again.")
            return

        # Login success
        self.db.update_user_last_login(email)
        self.db.set_active_user(email)
        
        app = MDApp.get_running_app()
        app.current_user = user
        
        if hasattr(app, 'users_screen') and app.users_screen:
            app.users_screen.load_user_data(email)
            
        # Trigger background sync to pull invoices for this email from Google Sheet
        from utils.sync_service import SyncService
        SyncService.sync_in_background()

        app.root.current = 'main_tabs'

    def goto_register(self, instance):
        app = MDApp.get_running_app()
        app.root.current = 'register'

    def goto_guest(self, instance):
        app = MDApp.get_running_app()
        app.current_user = None
        app.root.current = 'main_tabs'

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
