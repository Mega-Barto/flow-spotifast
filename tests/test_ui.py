# -*- coding: utf-8 -*-

import json
import sys


def test_flow_query_uses_handler(monkeypatch):
    monkeypatch.setattr(
        "plugin.ui.handle_query",
        lambda query, config: [
            {
                "Title": query or "dashboard",
                "SubTitle": "ok",
                "IcoPath": "assets/favicon.ico",
            }
        ],
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "main.py",
            json.dumps(
                {
                    "method": "query",
                    "parameters": ["now"],
                    "settings": {"volumeStepPercent": "9"},
                }
            ),
        ],
    )
    from plugin.ui import Main

    Main()
