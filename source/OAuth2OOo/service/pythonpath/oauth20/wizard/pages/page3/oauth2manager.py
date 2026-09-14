#!
# -*- coding: utf-8 -*-

"""
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-25 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   Permission is hereby granted, free of charge, to any person obtaining            ║
║   a copy of this software and associated documentation files (the "Software"),     ║
║   to deal in the Software without restriction, including without limitation        ║
║   the rights to use, copy, modify, merge, publish, distribute, sublicense,         ║
║   and/or sell copies of the Software, and to permit persons to whom the Software   ║
║   is furnished to do so, subject to the following conditions:                      ║
║                                                                                    ║
║   The above copyright notice and this permission notice shall be included in       ║
║   all copies or substantial portions of the Software.                              ║
║                                                                                    ║
║   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,                  ║
║   EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES                  ║
║   OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.        ║
║   IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY             ║
║   CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,             ║
║   TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE       ║
║   OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.                                    ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
"""

import unohelper

from com.sun.star.awt import XCallback

from com.sun.star.ui.dialogs.ExecutableDialogResults import OK

from com.sun.star.ui.dialogs import XWizardPage

from .oauth2view import OAuth2View

from ....unotool.helper import executeShell
from ....unotool.helper import getArgumentSet
from ....unotool.helper import getStringResource

from ....configuration import g_identifier


class OAuth2Manager(unohelper.Base,
                    XWizardPage,
                    XCallback):
    def __init__(self, ctx, wizard, model, pageid, parent):
        self._ctx = ctx
        self._wizard = wizard
        self._model = model
        self._pageid = pageid
        self._view = OAuth2View(ctx, parent, model.HandlerTimeout)
        self._resolver = getStringResource(ctx, g_identifier, 'dialogs', 'PageWizard3')

# XWizardPage
    @property
    def PageId(self):
        return self._pageid

    @property
    def Window(self):
        return self._view.getWindow()

    def activatePage(self):
        self._view.setStep(1)
        scopes, url = self._model.getAuthorizationData()
        executeShell(self._ctx, url)
        self._model.startServer(scopes, self.setProgress, self)

    def commitPage(self, _reason):
        return True

    def canAdvance(self):
        return self._model.isAuthorized()

# XCallback
    def notify(self, data):
        self._notify(**getArgumentSet(data))

# XComponent
    def dispose(self):
        pass

    def addEventListener(self, listener):
        pass

    def removeEventListener(self, listener):
        pass

# OAuth2Manager setter methods
    def setProgress(self, percent):
        self._view.setProgress(percent)

# OAuth2Manager private methods
    def _notify(self, scopes, provider, user, code, error):
        if error is None:
            error = self._model.registerToken(self._wizard, scopes, provider, user, code)
            if error is None:
                self._wizard.updateTravelUI()
                if self._model.closeWizard():
                    self._wizard.DialogWindow.endDialog(OK)
                else:
                    # FIXME: Cannot Wizard.travelNext() on OpenOffice
                    self._wizard.travelNext()
            else:
                self._view.showError(self._model.getTokenErrorTitle(self._resolver), error)
        else:
            self._view.showError(*self._model.getAuthorizationMessage(self._resolver, error))
