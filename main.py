# main.py
import os
import sys

# Auto-fix invalid system CA bundle path on Windows
for ca_var in ['CURL_CA_BUNDLE', 'REQUESTS_CA_BUNDLE', 'SSL_CERT_FILE']:
    val = os.environ.get(ca_var)
    if val and not os.path.exists(val):
        os.environ.pop(ca_var, None)

# Optional window sizing for desktop testing to mimic mobile display
from kivy.config import Config
Config.set('graphics', 'width', '420')
Config.set('graphics', 'height', '780')

from kivy.core.window import Window
from utils.theme import THEME_WINDOW_BG, THEME_NAV_PANEL, COLOR_ROYAL_BLUE, COLOR_ICE_WHITE, COLOR_PASTEL_ICE

Window.clearcolor = THEME_WINDOW_BG # Deep #0D47A1 background

from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.bottomnavigation import MDBottomNavigation, MDBottomNavigationItem

from ui.splash_screen import SplashScreen
from ui.login_screen import LoginScreen
from ui.registration_screen import RegistrationScreen
from ui.dashboard_screen import DashboardScreen
from ui.create_bill_screen import CreateBillScreen
from ui.review_bills_screen import ReviewBillsScreen
from ui.settings_screen import SettingsScreen
from ui.users_screen import UsersScreen
from utils.sync_service import SyncService
from utils.local_db import LocalDB

class VishwakarmaBillingApp(MDApp):
    def build(self):
        # Configure User-Defined Custom Palette
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.accent_palette = "LightBlue"

        self.current_user = None

        # Root ScreenManager supporting Navigation between Splash -> Login -> Register -> Main App
        self.screen_manager = MDScreenManager()

        # 1. Splash Screen
        self.splash_screen = SplashScreen(name='splash')
        self.screen_manager.add_widget(self.splash_screen)

        # 2. Login Screen
        self.login_screen = LoginScreen(name='login')
        self.screen_manager.add_widget(self.login_screen)

        # 3. Registration Screen
        self.register_screen = RegistrationScreen(name='register')
        self.screen_manager.add_widget(self.register_screen)

        # 4. Main App Tabs Container Screen
        main_tabs_screen = MDScreen(name='main_tabs')
        tabs_layout = MDBoxLayout(orientation='vertical')

        bottom_nav = MDBottomNavigation(
            panel_color=THEME_NAV_PANEL
        )

        # Tab 1: Dashboard / Overview
        nav_dashboard = MDBottomNavigationItem(
            name='dashboard',
            text='Overview',
            icon='view-dashboard-variant-outline'
        )
        self.dashboard_screen = DashboardScreen()
        nav_dashboard.add_widget(self.dashboard_screen)
        nav_dashboard.bind(on_tab_press=lambda item: self.dashboard_screen.build_ui())
        bottom_nav.add_widget(nav_dashboard)

        # Tab 2: Create Bill
        nav_create = MDBottomNavigationItem(
            name='create_bill',
            text='Create Bill',
            icon='plus-circle-outline'
        )
        self.create_screen = CreateBillScreen()
        nav_create.add_widget(self.create_screen)
        bottom_nav.add_widget(nav_create)

        # Tab 3: Review Bills
        nav_review = MDBottomNavigationItem(
            name='review_bills',
            text='Review',
            icon='file-search-outline'
        )
        self.review_screen = ReviewBillsScreen()
        nav_review.add_widget(self.review_screen)
        nav_review.bind(on_tab_press=lambda item: self.review_screen.build_ui())
        bottom_nav.add_widget(nav_review)

        # Tab 4: Settings
        nav_settings = MDBottomNavigationItem(
            name='settings',
            text='Settings',
            icon='cog-transfer-outline'
        )
        self.settings_screen = SettingsScreen()
        nav_settings.add_widget(self.settings_screen)
        nav_settings.bind(on_tab_press=lambda item: self.settings_screen.build_ui())
        bottom_nav.add_widget(nav_settings)

        # Tab 5: Users Profile Tab (Registered Business Data & Account Management)
        nav_users = MDBottomNavigationItem(
            name='users',
            text='Users',
            icon='account-circle-outline'
        )
        self.users_screen = UsersScreen()
        nav_users.add_widget(self.users_screen)
        nav_users.bind(on_tab_press=lambda item: self.users_screen.on_pre_enter())
        bottom_nav.add_widget(nav_users)

        tabs_layout.add_widget(bottom_nav)
        main_tabs_screen.add_widget(tabs_layout)
        self.screen_manager.add_widget(main_tabs_screen)

        # Check for persistent active user session
        db = LocalDB()
        active_email = db.get_active_user()
        if active_email:
            user = db.get_user(active_email)
            if user:
                self.current_user = user
                self.screen_manager.current = 'main_tabs'
            else:
                self.screen_manager.current = 'splash'
        else:
            self.screen_manager.current = 'splash'

        # Start non-blocking background sync on launch
        SyncService.sync_in_background()

        return self.screen_manager

if __name__ == "__main__":
    VishwakarmaBillingApp().run()
