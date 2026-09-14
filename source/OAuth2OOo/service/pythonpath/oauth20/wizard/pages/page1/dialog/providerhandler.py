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


class ProviderHandler(unohelper.Base,
                      XDialogEventHandler):
    def __init__(self, manager):
        self._manager = manager

    # XDialogEventHandler
    def callHandlerMethod(self, _dialog, event, method):
        try:
            handled = False
            if method == 'SetValue':
                self._manager.setValue()
                handled = True
            elif method == 'SetChallenge':
                self._manager.setChallenge(bool(event.Source.State))
                handled = True
            elif method == 'SetSignIn':
                self._manager.setSignIn(bool(event.Source.State))
                handled = True
            elif method == 'EnableHttpHandler':
                self._manager.setHttpHandler(True)
                handled = True
            elif method == 'DisableHttpHandler':
                self._manager.setHttpHandler(False)
                handled = True
            return handled
        except Exception:
            print("ProviderHandler.callHandlerMethod() ERROR: %s" % traceback.format_exc())

    def getSupportedMethodNames(self):
        return ('SetValue',
                'SetChallenge',
                'SetSignIn',
                'EnableHttpHandler',
                'DisableHttpHandler')
