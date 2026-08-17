# ui/splash_screen.py
import os
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDRectangleFlatButton, MDIconButton
from kivy.metrics import dp

from utils.theme import (
    THEME_CARD_BG, THEME_TEXT_MAIN, THEME_TEXT_SUBTITLE,
    THEME_BTN_BG, THEME_BTN_TEXT, COLOR_ROYAL_BLUE, COLOR_AZURE_BLUE, COLOR_ICE_WHITE, COLOR_PASTEL_ICE
)

class SplashScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()

        main_layout = MDBoxLayout(orientation='vertical', padding=dp(20), spacing=dp(16))

        scroll = MDScrollView()
        content = MDBoxLayout(orientation='vertical', spacing=dp(20), size_hint_y=None, padding=[dp(10), dp(20), dp(10), dp(30)])
        content.bind(minimum_height=content.setter('height'))

        # App Logo & Branding Header
        header_card = MDCard(
            orientation='vertical',
            padding=dp(24),
            spacing=dp(12),
            size_hint_y=None,
            height=dp(220),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(16)]
        )
        
        icon_btn = MDIconButton(
            icon="file-document-edit-outline",
            icon_size="64sp",
            pos_hint={'center_x': 0.5},
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE
        )
        header_card.add_widget(icon_btn)

        title_label = MDLabel(
            text="⚡ V-BILLINGS",
            font_style="H4",
            bold=True,
            halign="center",
            theme_text_color="Custom",
            text_color=COLOR_ICE_WHITE,
            size_hint_y=None,
            height=dp(40)
        )
        header_card.add_widget(title_label)

        sub_label = MDLabel(
            text="Smart Offline-First Invoicing & Business Management",
            font_style="Subtitle2",
            halign="center",
            theme_text_color="Custom",
            text_color=COLOR_PASTEL_ICE,
            size_hint_y=None,
            height=dp(30)
        )
        header_card.add_widget(sub_label)
        content.add_widget(header_card)

        # Feature Highlights Card
        features_card = MDCard(
            orientation='vertical',
            padding=dp(20),
            spacing=dp(14),
            size_hint_y=None,
            height=dp(230),
            md_bg_color=THEME_CARD_BG,
            radius=[dp(16)]
        )
        features_card.add_widget(MDLabel(
            text="✨ Key Features",
            font_style="Subtitle1",
            bold=True,
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            size_hint_y=None,
            height=dp(30)
        ))

        features = [
            ("receipt-text-check-outline", "Instant Professional PDF Invoices"),
            ("cloud-sync-outline", "Automatic Google Sheets Cloud Backup"),
            ("chart-timeline-variant", "Real-Time Dashboard & Sales Trackers"),
            ("account-circle-outline", "Customized Business Profile Branding")
        ]

        for icon, text in features:
            f_row = MDBoxLayout(orientation='horizontal', spacing=dp(12), size_hint_y=None, height=dp(32))
            f_row.add_widget(MDIconButton(
                icon=icon,
                icon_size="20sp",
                theme_text_color="Custom",
                text_color=COLOR_AZURE_BLUE
            ))
            f_row.add_widget(MDLabel(
                text=text,
                font_style="Body2",
                theme_text_color="Custom",
                text_color=THEME_TEXT_MAIN
            ))
            features_card.add_widget(f_row)

        content.add_widget(features_card)

        # Action Buttons Container
        actions_box = MDBoxLayout(orientation='vertical', spacing=dp(12), size_hint_y=None, height=dp(120))

        get_started_btn = MDRaisedButton(
            text="🚀 GET STARTED",
            font_style="Button",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(52),
            md_bg_color=THEME_BTN_BG,
            on_release=self.on_get_started
        )
        actions_box.add_widget(get_started_btn)

        login_btn = MDRectangleFlatButton(
            text="Already have an account? Login",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(44),
            theme_text_color="Custom",
            text_color=COLOR_AZURE_BLUE,
            line_color=COLOR_ROYAL_BLUE,
            on_release=self.on_login_click
        )
        actions_box.add_widget(login_btn)

        content.add_widget(actions_box)

        scroll.add_widget(content)
        main_layout.add_widget(scroll)
        self.add_widget(main_layout)

    def on_get_started(self, instance):
        app = MDApp.get_running_app()
        if hasattr(app, 'current_user') and app.current_user:
            app.root.current = 'main_tabs'
        else:
            app.root.current = 'login'

    def on_login_click(self, instance):
        app = MDApp.get_running_app()
        app.root.current = 'login'
