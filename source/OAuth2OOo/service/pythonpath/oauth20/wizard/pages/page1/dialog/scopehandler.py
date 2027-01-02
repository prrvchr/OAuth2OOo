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

import unohelper

from com.sun.star.awt import XDialogEventHandler

import traceback


class ScopeHandler(unohelper.Base,
                   XDialogEventHandler):
    def __init__(self, manager):
        self._manager = manager

    # XDialogEventHandler
    def callHandlerMethod(self, _dialog, event, method):
        try:
            handled = False
            if method == 'Select':
                selected = event.Source.getSelectedItemPos() != -1
                self._manager.selectScopeValue(selected)
                handled = True
            elif method == 'Set':
                self._manager.setScopeValue(event.Source.Text.strip())
                handled = True
            elif method == 'Add':
                self._manager.addScopeValue()
                handled = True
            elif method == 'Remove':
                self._manager.removeScopeValue()
                handled = True
            return handled
        except Exception:
            print("ScopeHandler.callHandlerMethod() ERROR: %s" % traceback.format_exc())

    def getSupportedMethodNames(self):
        return ('Select',
                'Set',
                'Add',
                'Remove')
