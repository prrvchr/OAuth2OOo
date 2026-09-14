#!
# -*- coding: utf-8 -*-

"""
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-27 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   This Source Code Form is subject to the terms of the Mozilla Public              ║
║   License, v. 2.0. If a copy of the MPL was not distributed with this              ║
║   file, You can obtain one at https://mozilla.org/MPL/2.0/.                        ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
"""

from ..unotool.helper import getDialog

from ..configuration import g_identifier


class UserView():
    def __init__(self, ctx, handler, parent, title, label):
        self._dialog = getDialog(ctx, g_identifier, 'UserDialog', handler, parent)
        self._dialog.setTitle(title)
        self._getLabel().Text = label

# UserView getter methods
    def execute(self):
        return self._dialog.execute()

    def getUser(self):
        return self._getUser().Text.strip()

# UserView setter methods
    def dispose(self):
        self._dialog.dispose()

    def enableOkButton(self, enabled):
        self._getOkButton().Model.Enabled = enabled

# UserView private getter control methods
    def _getUser(self):
        return self._dialog.getControl('TextField1')

    def _getLabel(self):
        return self._dialog.getControl('Label1')

    def _getOkButton(self):
        return self._dialog.getControl('CommandButton2')
