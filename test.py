# -*- coding: utf-8 -*-

import json
import sys

from plugin.ui import Main

if __name__ == "__main__":
    query = " ".join(sys.argv[1:])
    sys.argv = [
        sys.argv[0],
        json.dumps({"method": "query", "parameters": [query], "settings": {}}),
    ]
    Main()
