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
        self._window = getContainerWindow(ctx, parent, handler, g_identifier, 'PageWizard4')

# OAuth2View getter methods
    def getWindow(self):
        return self._window

    def hasError(self):
        return self._window.Model.Step == 2

# OAuth2View setter methods
    def initView(self, title, never, scopes, access, refresh, expires):
        self._getTitle().Text = title
        self._getUpdateButton().Model.Enabled = not never
        self._getDeleteButton().Model.Enabled = True
        self._getRefreshButton().Model.Enabled = not never
        self.setToken(never, scopes, access, refresh, expires)

    def setToken(self, _never, scopes, access, refresh, expires):
        control = self._getScopes()
        control.Model.StringItemList = scopes
        if control.ItemCount > 0:
            control.selectItemPos(0, True)
        self._getAccess().Text = access
        self._getRefresh().Text = refresh
        self._getExpires().Text = expires
        self._window.Model.Step = 1

    def showError(self, message):
        self._getErrorText().Text = message
        self._getUpdateButton().Model.Enabled = False
        self._getDeleteButton().Model.Enabled = False
        self._window.Model.Step = 2

# OAuth2View private getter control methods
    def _getTitle(self):
        return self._window.getControl('Label1')

    def _getScopes(self):
        return self._window.getControl('ListBox1')

    def _getRefresh(self):
        return self._window.getControl('Label4')

    def _getAccess(self):
        return self._window.getControl('Label6')

    def _getExpires(self):
        return self._window.getControl('Label8')

    def _getErrorText(self):
        return self._window.getControl('TextField1')

    def _getUpdateButton(self):
        return self._window.getControl('CommandButton1')

    def _getDeleteButton(self):
        return self._window.getControl('CommandButton2')

    def _getRefreshButton(self):
        return self._window.getControl('CommandButton3')
