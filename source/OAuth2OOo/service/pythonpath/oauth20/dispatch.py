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

import uno
import unohelper

from com.sun.star.frame.DispatchResultState import FAILURE

from com.sun.star.frame import FeatureStateEvent

from com.sun.star.frame import XNotifyingDispatch

from .wizard.helper import showOAuth2Wizard

from .unotool.helper import createMessageBox
from .unotool.helper import getStringResource

from .config.configuration import State

from .configuration import g_identifier


class Dispatch(unohelper.Base,
               XNotifyingDispatch):
    def __init__(self, ctx, frame):
        self._ctx = ctx
        self._frame = frame
        self._listeners = []
        self._resources = {'Title': 'Dispatch.ErrorBox.Title',
                           'Message': 'Dispatch.ErrorBox.Message'}

# XNotifyingDispatch
    def dispatchWithNotification(self, uri, arguments, listener):
        state, result = self.dispatch(uri, arguments)
        struct = 'com.sun.star.frame.DispatchResultEvent'
        notification = uno.createUnoStruct(struct, self, state, result)
        listener.dispatchFinished(notification)

    def dispatch(self, uri, arguments):
        state = FAILURE
        result = ()
        if State.restart:
            self._showMessageBox()
        elif uri.Path == 'Wizard':
            state, result = showOAuth2Wizard(self._ctx, **arguments)
        return state, result

    def addStatusListener(self, listener, url):
        state = FeatureStateEvent()
        state.FeatureURL = url
        state.IsEnabled = True
        # state.State = True
        listener.statusChanged(state)
        self._listeners.append(listener)

    def removeStatusListener(self, listener, _url):
        if listener in self._listeners:
            self._listeners.remove(listener)

    # Show MessageBox Error
    def _showMessageBox(self):
        resolver = getStringResource(self._ctx, g_identifier, 'dialogs', 'MessageBox')
        title = resolver.resolveString(self._resources.get('Title'))
        message = resolver.resolveString(self._resources.get('Message'))
        dialog = createMessageBox(self._ctx, title, message)
        dialog.execute()
        dialog.dispose()
