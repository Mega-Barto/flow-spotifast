# -*- coding: utf-8 -*-

import copy
from typing import List

from flowlauncher import FlowLauncher

from plugin.config import runtime_config
from plugin.controller import context_menu, execute, handle_query
from plugin.errors import SpotifastError
from plugin.templates import ACTION_TEMPLATE, RESULT_TEMPLATE


class Main(FlowLauncher):
    def __init__(self):
        self.messages_queue = []
        super().__init__()

    @property
    def settings(self):
        return self.rpc_request.get("settings") or {}

    def sendNormalMess(self, title: str, subtitle: str):
        message = copy.deepcopy(RESULT_TEMPLATE)
        message["Title"] = title
        message["SubTitle"] = subtitle
        self.messages_queue.append(message)

    def sendActionMess(self, title: str, subtitle: str, method: str, value: List):
        message = copy.deepcopy(RESULT_TEMPLATE)
        message["Title"] = title
        message["SubTitle"] = subtitle
        action = copy.deepcopy(ACTION_TEMPLATE)
        action["JsonRPCAction"]["method"] = method
        action["JsonRPCAction"]["parameters"] = value
        message.update(action)
        self.messages_queue.append(message)

    def _config(self):
        return runtime_config(self.settings)

    def query(self, param: str = "") -> List[dict]:
        self.messages_queue = handle_query(param, self._config())
        return self.messages_queue

    def context_menu(self, data=None) -> List[dict]:
        if isinstance(data, dict) and data.get("menu") == "now":
            return context_menu()
        return []

    def run_cli(self, *args):
        try:
            execute(list(args), self._config())
        except SpotifastError as exc:
            self.debug(str(exc))
