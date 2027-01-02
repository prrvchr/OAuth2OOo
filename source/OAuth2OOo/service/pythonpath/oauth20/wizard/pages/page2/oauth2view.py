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

from ....unotool.helper import getContainerWindow

from ....configuration import g_identifier


class OAuth2View():
    def __init__(self, ctx, handler, parent):
        self._window = getContainerWindow(ctx, parent, handler, g_identifier, 'PageWizard2')

# OAuth2View getter methods
    def getWindow(self):
        return self._window

    def isAccepted(self):
        return bool(self._getAccept().State)

    def getUrl(self):
        return self._getUrl().Text.strip()

# OAuth2View setter methods
    def setUrl(self, url):
        control = self._getUrl()
        control.Text = url
        control.Model.HelpText = url

# OAuth2View private getter control methods
    def _getUrl(self):
        return self._window.getControl('TextField1')

    def _getAccept(self):
        return self._window.getControl('CheckBox1')
