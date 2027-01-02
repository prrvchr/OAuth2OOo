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

from .....unotool.helper import getDialog

from .....configuration import g_identifier


class ScopeView():
    def __init__(self, ctx, handler, parent, title, scopes):
        self._dialog = getDialog(ctx, g_identifier, 'ScopeDialog', handler, parent)
        self._dialog.setTitle(title)
        self._getScopes().Model.StringItemList = scopes
        self._updateOk()

# ProviderView getter methods
    def execute(self):
        return self._dialog.execute()

    def getScope(self):
        return self._getScope().Text.strip()

    def hasScopes(self):
        return self._getScopes().ItemCount > 0

    def getScopeValues(self):
        control = self._getScopes()
        return control.Model.StringItemList if control.ItemCount else ()

# ProviderView setter methods
    def dispose(self):
        self._dialog.dispose()

    def updateAdd(self, enabled):
        self._getAddButton().Model.Enabled = enabled

    def updateRemove(self, enabled):
        self._getRemoveButton().Model.Enabled = enabled

    def addScope(self):
        scope = self._getScope()
        scopes = self._getScopes()
        scopes.addItem(scope.Text.strip(), scopes.ItemCount)
        scope.Text = ''
        self._updateOk()

    def removeScope(self):
        control = self._getScopes()
        control.removeItems(control.getSelectedItemPos(), 1)
        self.updateRemove(False)
        self._updateOk()

# ScopeView private setter methods
    def _updateOk(self):
        self._getOkButton().Model.Enabled = self._getScopes().ItemCount > 0

# ScopeView private getter control methods
    def _getScopes(self):
        return self._dialog.getControl('ListBox1')

    def _getScope(self):
        return self._dialog.getControl('TextField1')

    def _getAddButton(self):
        return self._dialog.getControl('CommandButton1')

    def _getRemoveButton(self):
        return self._dialog.getControl('CommandButton2')

    def _getOkButton(self):
        return self._dialog.getControl('CommandButton4')
