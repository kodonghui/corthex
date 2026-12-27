"""Paint, typography and spacing for the board and stage themes."""

FONT_FAMILY = "Pretendard, 'Pretendard Variable', 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif"
WIDTHS = (960, 1200, 1440, 1600)
ROLES = {
    "person": ("Person", "사람", "person"),
    "ai": ("AI", "AI", "ai"),
    "automatic": ("Automatic", "자동", "auto"),
    "system": ("System", "시스템", "auto"),
}
ROLE_ICONS = {"person": "user", "ai": "bot", "automatic": "gear", "system": "server"}

PILL_SIZE, PILL_HEIGHT = 12, 22
SMALL_PILL_SIZE, SMALL_PILL_HEIGHT = 11, 19
WIRE_PILL_HEIGHT, WIRE_PILL_PADDING = 24, 10
BADGE_GAP, BADGE_NAME_GAP = 6, 8
NUMBER_SIDE, NUMBER_TEXT, NUMBER_PADDING, NUMBER_GAP = 24, 13, 5, 8

LINE_LABELS = {
    "pass": ("Pass", "전달"),
    "read": ("Read", "읽기"),
    "write": ("Write", "쓰기"),
    "key": ("Key path", "강조 흐름"),
    "block": ("Restrict", "제한"),
    "back": ("Response", "응답"),
    "grade": ("Grade", "채점"),
}

METRICS = {
    "margin": 56, "board_inset": 28,
    "card_padding": 12, "card_min_width": 210,
    "column_gap": 76, "row_gap": 62, "track_gap": 18, "outer_track": 28,
    "badge_size": 32, "card_header": 54, "row_height": 33,
    "row_highlight_inset": 6, "pill_radius": 6, "pill_padding": 8, "pill_gap": 6,
    "name_size": 15, "body_size": 13.5, "detail_size": 12, "source_size": 11.5,
    "icon_stroke": 1.9, "line_label_size": 13, "line_space": 10,
    "step_title_size": 13, "note_size": 12, "note_offset": 15, "note_rise": 11,
    "legend_size": 12.5, "legend_sample": 26, "legend_label_gap": 8, "legend_spacing": 24, "legend_row_gap": 26,
    "white": "#ffffff", "gap_dash": "3 4", "outside_dash": "6 4",
    "lane_dash": "5 4", "bar_gap": 6,
}

BOARD = {
    **METRICS, "name": "board",
    "content_top": 122, "footer_space": 74, "title_size": 21, "summary_size": 14,
    "title_weight": 600, "tag_size": 13, "badge_text_size": 14,
    "ink": "#17181d", "sub": "#626a77", "faint": "#98a0ad",
    "hairline": "#e7ebf0", "card_border": "#dfe5ec", "card": "#ffffff",
    "card_radius": 11, "key_radius": 0, "key_border": "#d0622a",
    "key_row": "#fdf3ea", "inner": "#f6f8fb", "inner_border": "#e6ebf1",
    "on_background": "#3d4450", "source": "#7a828f",
    "panel": "rgba(255,255,255,.55)", "panel_border": "#cfd7e2",
    "panel_radius": 16, "strip": "#e1e5ea", "lane": "#ffffff", "row_gap_small": 3,
    "icon_radius": 8, "icon_border": "rgba(30,50,90,.07)",
    "wire_radius": 8, "arrow_length": 7.5, "arrow_filled": False, "port_radius": 2.6,
    "label_on_line": False, "wire_label_rise": 13,
    "shadow": (3, 5, "#2b3f66", .10),
    "background": "#4577ea", "background_blur": 60,
    "plate_border": "rgba(255,255,255,.7)", "plate_shadow": (14, 22, "#1b2a55", .30),
    "plate_stops": ((0, "#e9f0f9", .97), (.55, "#eef1f5", .965), (1, "#f4f0ea", .965)),
    "dots": "#b9c4d3",
    "wash": ("#8fb7f7", "#2f5fe0", "#f6d9bd", "#ef8c49",
             "#bcd3f8", "#f0a062", "#43307f", "#e2652d"),
    "tone": {
        "green": ("#e1f2e8", "#2f8f5b"), "pink": ("#f8edf1", "#b8476f"),
        "orange": ("#f9ebdf", "#c9632a"), "blue": ("#e4edf6", "#3a66c9"),
        "violet": ("#ebe8f8", "#6a55c2"), "gray": ("#eceff3", "#5d6470"),
    },
    "pill": {
        "off": ("#eceff4", "#4c5461", "none"), "ok": ("#e4f0ec", "#256f4a", "none"),
        "warn": ("#fcedcc", "#80570c", "none"), "bad": ("#fae5e0", "#a63c26", "none"),
        "info": ("#e4edf6", "#2f56b3", "none"), "person": ("#dce7ff", "#233a82", "none"),
        "ai": ("#fbe7d9", "#774019", "none"), "auto": ("#e6e7e8", "#42464b", "none"),
        "key": ("#fdf0e6", "#b04c17", "#e9b592"), "file": ("#ffffff", "#626a77", "#dfe5ec"),
    },
    # Each entry is stroke, width and dash pattern.
    "wire": {
        "pass": ("#7d8693", 1.5, ""), "read": ("#4368da", 1.6, ""),
        "write": ("#d0622a", 1.8, ""), "key": ("#d0622a", 1.8, ""),
        "block": ("#b8476f", 1.5, ""), "back": ("#7d8693", 1.5, "5 4"),
        "grade": ("#7d8693", 1.5, "2 4"),
    },
    "wire_ink": {
        "pass": "#5d6673", "read": "#3357c4", "write": "#b9501c", "key": "#b9501c",
        "block": "#a63c62", "back": "#5d6673", "grade": "#5d6673",
    },
    "bar": ("#d6e2fa", "#26407f", "none"),
    "bar_key": ("url(#hatch)", "#8f3d12", "#d0622a"),
    "hatch": ("#e9b592", "#fdf3ea"),
    "total": ("#4368da", "#87a3e2", "#ffffff"),
    "activity": ("#c9d8f7", "#f3c7a8"),
}

STAGE = {
    **METRICS, "name": "stage",
    "content_top": 218, "footer_space": 72, "title_size": 46, "summary_size": 17,
    "title_weight": 500, "tag_size": 15, "badge_text_size": 14,
    "ink": "#1b1f33", "sub": "#6a7089", "faint": "#9aa0b8",
    "hairline": "#e8eaf3", "card_border": "none", "card": "#ffffff",
    "card_radius": 12, "key_radius": 4, "key_border": "rgba(255,255,255,.30)",
    "key_row": "#fff8e2", "inner": "#f5f6fc", "inner_border": "#e6e8f4",
    "on_background": "#eef0ff", "source": "#c3c9f7",
    "panel": "rgba(255,255,255,.10)", "panel_border": "rgba(255,255,255,.42)",
    "panel_radius": 18, "strip": "rgba(255,255,255,.14)",
    "lane": "rgba(255,255,255,.07)", "row_gap_small": 12,
    "icon_radius": 7, "icon_border": "none",
    "wire_radius": 9, "arrow_length": 9, "arrow_filled": True, "port_radius": 4,
    "label_on_line": True, "wire_label_rise": 0, "line_label_size": 12.5,
    "shadow": (6, 9, "#0a0550", .22),
    "background": "url(#navy)", "background_blur": 90,
    "navy_stops": ((0, "#150c81", 1), (.42, "#2a2a9c", 1), (1, "#3f58ce", 1)),
    "wash": ("#4a35c9", "#5b7be6"),
    "tone": {
        "green": ("#dff3ea", "#13795b"), "pink": ("#fbe6ee", "#c03a6b"),
        "orange": ("#fdeed2", "#a8680a"), "blue": ("#2f4bc0", "#ffffff"),
        "violet": ("#e9e4fb", "#6340c4"), "gray": ("#e8eaf4", "#4d5575"),
    },
    "pill": {
        "off": ("#eef0f7", "#50577a", "none"), "ok": ("#e4f0ec", "#1c6b4d", "none"),
        "warn": ("#fcedcc", "#7a5208", "none"), "bad": ("#fae5e0", "#a63422", "none"),
        "info": ("#e3e8fc", "#2f45b5", "none"), "person": ("#2d5bd3", "#ffffff", "none"),
        "ai": ("#fbe0cc", "#74390f", "none"), "auto": ("#e6e8ef", "#434a63", "none"),
        "key": ("#fff3cf", "#6b4a00", "none"), "file": ("#ffffff", "#6a7089", "#e0e3f0"),
        "tag": ("#a6f6f7", "#17306b", "none"),
        "status": ("#3a40b4", "#ffffff", "#9aa1f6"),
    },
    "wire": {
        "pass": ("#aeb4fb", 1.8, ""), "read": ("#6fe3e6", 1.8, ""),
        "write": ("#fff0b8", 2, ""), "key": ("#fff0b8", 2, ""),
        "block": ("#ff9fc0", 1.8, ""), "back": ("#6fe3e6", 1.8, "5 4"),
        "grade": ("#aeb4fb", 1.8, "2 4"),
    },
    "port_ring": {
        "pass": "#8687f1", "read": "#1fa7ad", "write": "#caa22c", "key": "#caa22c",
        "block": "#d94f83", "back": "#1fa7ad", "grade": "#8687f1",
    },
    "wire_ink": dict.fromkeys(LINE_LABELS, "#ffffff"),
    "wire_pill": {
        "pass": ("#3a40b4", "#ffffff", "#9aa1f6"), "read": ("#a6f6f7", "#123a5e", "none"),
        "write": ("#fff0b8", "#4d3600", "none"), "key": ("#fff0b8", "#4d3600", "none"),
        "block": ("#ffd3e2", "#7c1f45", "none"), "back": ("#a6f6f7", "#123a5e", "none"),
        "grade": ("#3a40b4", "#ffffff", "#9aa1f6"),
    },
    "bar": ("#dfe5fd", "#2a3a95", "none"), "bar_key": ("#fff0b8", "#5a3f00", "#e6c45e"),
    "hatch": ("#f6dfa6", "#fff8e4"), "total": ("#4a63d8", "#8ea0ee", "#ffffff"),
    "activity": ("#8687f1", "#fff0b8"),
}

BOARD["pill"]["status"] = (BOARD["ink"], BOARD["white"], "none")
BOARD["pill"]["tag"] = BOARD["pill"]["off"]

THEMES = {"board": BOARD, "stage": STAGE}

EVENT_STORMING_PILLS = {
    "board": {
        "event": ("#f9dfd2", "#8a3c19", "none"),
        "command": ("#e1edfd", "#234786", "none"),
        "policy": ("#f0e6fa", "#53317c", "none"),
        "actor": ("#fff0c7", "#694b04", "none"),
        "external": ("#fce4ee", "#7b2854", "none"),
        "read-model": ("#e0f1e6", "#225c3b", "none"),
        "question": ("#fbe4e4", "#8a2529", "none"),
    },
    "stage": {
        "event": ("#ffdecb", "#85380e", "none"),
        "command": ("#dce8ff", "#273f86", "none"),
        "policy": ("#ece0fd", "#522d80", "none"),
        "actor": ("#fff1b9", "#654700", "none"),
        "external": ("#ffdfef", "#792650", "none"),
        "read-model": ("#d9f1e4", "#1c5737", "none"),
        "question": ("#ffdade", "#84232a", "none"),
    },
}

MINDMAP_TONES = {
    "board": {**BOARD["tone"], "teal": ("#def3f3", "#216d72")},
    "stage": {**STAGE["tone"], "blue": STAGE["pill"]["info"][:2], "teal": ("#dff4f4", "#1e666b")},
}

# Each comparison color is the badge fill, ink, and connecting stroke.
COMPARISON_COLORS = {
    "board": {
        "changed": ("#e4edf6", "#2f56b3", "#4168ca"),
        "added": ("#e1f2e8", "#226040", "#27805b"),
        "removed": ("#fae4ee", "#7b2854", "#ad3e6b"),
    },
    "stage": {
        "changed": ("#e3e8fc", "#2f45b5", "#91b6ff"),
        "added": ("#dff3ea", "#1c6b4d", "#80e2b2"),
        "removed": ("#ffdfef", "#792650", "#ff9ec6"),
    },
}
