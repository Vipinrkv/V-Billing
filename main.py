# main.py
import os
import sys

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

from ui.dashboard_screen import DashboardScreen
from ui.create_bill_screen import CreateBillScreen
from ui.review_bills_screen import ReviewBillsScreen
from ui.settings_screen import SettingsScreen
from utils.sync_service import SyncService

class VishwakarmaBillingApp(MDApp):
    def build(self):
        # Configure User-Defined Custom Palette
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.accent_palette = "LightBlue"

        # Main Root Layout
        root_layout = MDBoxLayout(orientation='vertical')

        # Navigation Bar with Dark Navy (#0D47A1) Background and Royal Blue Highlights
        bottom_nav = MDBottomNavigation(
            panel_color=THEME_NAV_PANEL
        )

        # Tab 1: Dashboard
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

        root_layout.add_widget(bottom_nav)

        # Start non-blocking background sync on launch
        SyncService.sync_in_background()

        return root_layout

if __name__ == "__main__":
    VishwakarmaBillingApp().run()

