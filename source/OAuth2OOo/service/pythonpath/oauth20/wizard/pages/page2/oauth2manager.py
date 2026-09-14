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

from com.sun.star.ui.dialogs import XWizardPage

from .oauth2handler import WindowHandler

from .oauth2view import OAuth2View

from ....unotool.helper import executeShell


class OAuth2Manager(unohelper.Base,
                    XWizardPage):
    def __init__(self, ctx, wizard, model, pageid, parent):
        self._ctx = ctx
        self._wizard = wizard
        self._model = model
        self._pageid = pageid
        self._view = OAuth2View(ctx, WindowHandler(self), parent)

# XWizardPage
    @property
    def PageId(self):
        return self._pageid

    @property
    def Window(self):
        return self._view.getWindow()

    def activatePage(self):
        self._view.setUrl(self._model.getAuthorizationUrl())

    def commitPage(self, _reason):
        return True

    def canAdvance(self):
        return self._view.isAccepted()

# XComponent
    def dispose(self):
        pass

    def addEventListener(self, listener):
        pass

    def removeEventListener(self, listener):
        pass

# OAuth2Manager setter methods
    def acceptTerms(self):
        self._wizard.updateTravelUI()

    def loadTermsOfUse(self):
        executeShell(self._ctx, self._model.getTermsOfUse())

    def loadPrivacyPolicy(self):
        executeShell(self._ctx, self._model.getPrivacyPolicy())
