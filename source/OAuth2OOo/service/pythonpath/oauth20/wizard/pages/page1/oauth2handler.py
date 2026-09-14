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

from com.sun.star.awt import XContainerWindowEventHandler

import traceback


class WindowHandler(unohelper.Base,
                    XContainerWindowEventHandler):
    def __init__(self, manager):
        self._manager = manager

    # XContainerWindowEventHandler
    def callHandlerMethod(self, _window, event, method):
        try:
            handled = False
            if method == 'SetUser':
                self._manager.setUser(event.Source.Text.strip())
                handled = True
            elif method == 'SetUrl':
                control = event.Source
                item = control.Text.strip()
                # TODO: OpenOffice has strange behavior if StringItemList is empty
                items = control.getItems() if control.getItemCount() > 0 else ()
                self._manager.setUrl(item, item in items)
                handled = True
            elif method == 'AddUrl':
                self._manager.addUrl()
                handled = True
            elif method == 'SaveUrl':
                self._manager.saveUrl()
                handled = True
            elif method == 'RemoveUrl':
                self._manager.removeUrl()
                handled = True
            elif method == 'SetProvider':
                control = event.Source
                item = control.Text.strip()
                # TODO: OpenOffice has strange behavior if StringItemList is empty
                items = control.getItems() if control.getItemCount() > 0 else ()
                self._manager.setProvider(item, item in items)
                handled = True
            elif method == 'AddProvider':
                self._manager.addProvider()
                handled = True
            elif method == 'EditProvider':
                self._manager.editProvider()
                handled = True
            elif method == 'RemoveProvider':
                self._manager.removeProvider()
                handled = True
            elif method == 'SetScope':
                control = event.Source
                item = control.Text.strip()
                # TODO: OpenOffice has strange behavior if StringItemList is empty
                items = control.getItems() if control.getItemCount() > 0 else ()
                self._manager.setScope(item, item in items)
                handled = True
            elif method == 'AddScope':
                self._manager.addScope()
                handled = True
            elif method == 'EditScope':
                self._manager.editScope()
                handled = True
            elif method == 'RemoveScope':
                self._manager.removeScope()
                handled = True
            return handled
        except Exception:
            print("WindowHandler.callHandlerMethod() ERROR: %s" % traceback.format_exc())

    def getSupportedMethodNames(self):
        return ('SetUser',
                'SetUrl',
                'AddUrl',
                'SaveUrl',
                'RemoveUrl',
                'SetProvider',
                'AddProvider',
                'EditProvider',
                'RemoveProvider',
                'SetScope',
                'AddScope',
                'EditScope',
                'RemoveScope')
