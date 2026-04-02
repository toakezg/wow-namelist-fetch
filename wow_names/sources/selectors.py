from __future__ import annotations

# Keep Wowhead-specific paths and parsing seams in one file so selector fixes stay local.
WOWHEAD_CATEGORY_CONFIG: dict[str, dict] = {
    "spells": {
        "url": "https://www.wowhead.com/spells",
        "mode": "embedded_variable",
        "variable_name": "listviewspells",
        "cache_suffix": "html",
    },
    "npcs": {
        "url": "https://www.wowhead.com/npcs",
        "mode": "inline_listview_data",
        "listview_id": "npcs",
        "cache_suffix": "html",
    },
    "factions": {
        "url": "https://www.wowhead.com/factions",
        "mode": "inline_listview_data",
        "listview_id": "factions",
        "cache_suffix": "html",
    },
    "zones": {
        "url": "https://www.wowhead.com/zones",
        "mode": "unsupported",
        "reason": "Wowhead zones currently render without an embedded list payload in the initial HTML response.",
        "cache_suffix": "html",
    },
    "objects": {
        "url": "https://www.wowhead.com/objects",
        "mode": "unsupported",
        "reason": "Wowhead objects currently render without an embedded list payload in the initial HTML response.",
        "cache_suffix": "html",
    },
}
