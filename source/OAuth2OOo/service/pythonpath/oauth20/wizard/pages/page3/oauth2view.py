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
    def __init__(self, ctx, parent, timeout):
        self._window = getContainerWindow(ctx, parent, None, g_identifier, 'PageWizard3')
        self._getProgressBar().setRange(0, timeout)

# OAuth2View getter methods
    def getWindow(self):
        return self._window

# OAuth2View setter methods
    def setStep(self, step):
        self._window.Model.Step = step

    def setProgress(self, value):
        self._getProgressBar().Value = value

    def showError(self, title, message):
        self._window.Model.Step = 2
        self._getErrorTitle().Text = title
        self._getErrorText().Text = message

# OAuth2View private getter control methods
    def _getProgressBar(self):
        return self._window.getControl('ProgressBar1')

    def _getErrorTitle(self):
        return self._window.getControl('Label2')

    def _getErrorText(self):
        return self._window.getControl('TextField1')
