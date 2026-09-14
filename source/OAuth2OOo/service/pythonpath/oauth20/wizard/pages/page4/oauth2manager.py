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

from com.sun.star.ui.dialogs.ExecutableDialogResults import OK

from com.sun.star.uno import Exception as UnoException

from com.sun.star.ui.dialogs import XWizardPage

from .oauth2handler import WindowHandler

from .oauth2view import OAuth2View

from ....unotool.helper import createMessageBox
from ....unotool.helper import getStringResource

from ....configuration import g_identifier


class OAuth2Manager(unohelper.Base,
                    XWizardPage):
    def __init__(self, ctx, wizard, model, pageid, parent):
        self._ctx = ctx
        self._wizard = wizard
        self._model = model
        self._pageid = pageid
        self._view = OAuth2View(ctx, WindowHandler(self), parent)
        self._resolver = getStringResource(ctx, g_identifier, 'dialogs', 'PageWizard4')

# XWizardPage
    @property
    def PageId(self):
        return self._pageid

    @property
    def Window(self):
        return self._view.getWindow()

    def activatePage(self):
        self._view.initView(*self._model.getTokenData(self._resolver))
        self._wizard.activatePath(1, True)

    def commitPage(self, _reason):
        return True

    def canAdvance(self):
        return not self._view.hasError()

# XComponent
    def dispose(self):
        pass

    def addEventListener(self, listener):
        pass

    def removeEventListener(self, listener):
        pass

# OAuth2Manager setter methods
    def updateToken(self):
        self._view.setToken(*self._model.getUserTokenData(self._resolver))

    def deleteUser(self):
        dialog = createMessageBox(self._ctx, *self._model.getMessageBoxData())
        if dialog.execute() == OK:
            self._model.deleteUser()
            self._wizard.travelPrevious()
        dialog.dispose()

    def refreshToken(self):
        try:
            self._model.refreshToken(self._wizard)
        except UnoException as e:
            self._view.showError(e.Message)
            self._wizard.updateTravelUI()
        else:
            self._view.setToken(*self._model.getUserTokenData(self._resolver))
