# -*- coding: utf-8 -*-

import gettext

from plugin.settings import LOCAL, TRANSLATIONS_PATH

try:
    translation = gettext.translation(
        "messages",
        TRANSLATIONS_PATH,
        languages=[LOCAL, "en_US"],
    )
    _l = translation.gettext
except OSError:

    def _l(message: str) -> str:
        return message
