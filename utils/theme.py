# utils/theme.py

"""
User-defined Theme Palette:
0D47A1 - Dark Navy Blue
2196F3 - Vivid Royal Blue
90CAF9 - Soft Sky Blue
E3F2FD - Ice Light Blue
2C5EAD - Slate Navy Blue
1591DC - Bright Cobalt Blue
4BB8FA - Azure Blue
C4E2F5 - Pastel Ice Blue
"""

COLOR_DARK_NAVY = (0.051, 0.278, 0.631, 1)      # #0D47A1
COLOR_ROYAL_BLUE = (0.129, 0.588, 0.953, 1)     # #2196F3
COLOR_SKY_BLUE = (0.565, 0.792, 0.976, 1)       # #90CAF9
COLOR_ICE_WHITE = (0.890, 0.949, 0.992, 1)      # #E3F2FD
COLOR_SLATE_NAVY = (0.173, 0.369, 0.678, 1)     # #2C5EAD
COLOR_COBALT_BLUE = (0.082, 0.569, 0.863, 1)    # #1591DC
COLOR_AZURE_BLUE = (0.294, 0.722, 0.980, 1)     # #4BB8FA
COLOR_PASTEL_ICE = (0.769, 0.886, 0.961, 1)     # #C4E2F5

# UI Component Theme Assignments
THEME_WINDOW_BG = (0.035, 0.196, 0.447, 1)      # Deep 0D47A1 tint for window clearcolor
THEME_CARD_BG = COLOR_SLATE_NAVY                 # #2C5EAD for cards & containers
THEME_NAV_PANEL = COLOR_DARK_NAVY               # #0D47A1 for bottom nav bar

THEME_TEXT_MAIN = COLOR_ICE_WHITE               # #E3F2FD for main headings & primary text
THEME_TEXT_SUBTITLE = COLOR_AZURE_BLUE           # #4BB8FA for subtitles
THEME_TEXT_CAPTION = COLOR_SKY_BLUE              # #90CAF9 for captions & secondary info

THEME_BTN_BG = COLOR_ROYAL_BLUE                 # #2196F3 for primary action buttons
THEME_BTN_TEXT = COLOR_ICE_WHITE                # #E3F2FD for button text
THEME_LINE_ACCENT = COLOR_COBALT_BLUE           # #1591DC for flat button outlines & icons

TEXT_FIELD_KWARGS = {
    "mode": "rectangle",
    "text_color_normal": COLOR_ICE_WHITE,
    "text_color_focus": COLOR_ICE_WHITE,
    "hint_text_color_normal": COLOR_PASTEL_ICE,
    "hint_text_color_focus": COLOR_AZURE_BLUE,
    "line_color_normal": (0.565, 0.792, 0.976, 0.8),
    "line_color_focus": COLOR_COBALT_BLUE,
    "icon_left_color_normal": COLOR_SKY_BLUE,
    "icon_left_color_focus": COLOR_AZURE_BLUE,
}
