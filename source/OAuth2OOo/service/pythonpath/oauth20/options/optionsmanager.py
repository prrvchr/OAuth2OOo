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

from com.sun.star.logging.LogLevel import INFO
from com.sun.star.logging.LogLevel import SEVERE

from .optionsmodel import OptionsModel

from .optionsview import OptionsView

from .optionshandler import OptionsListener

from .logger.logmanager import LogManager

from .setup.setuphandler import SetupHandler

from .setup.setupmanager import SetupManager

from ..config.restart import Restart

from ..runner.listener import DispatchListener

from ..setup.setupcheck import SetupCheck

from ..setup.setupjob import SetupJob

from ..setup.setupstate import SetupState

from ..editor.helper import showEditor

from ..setup.task.helper import validateRequirements

from ..setup.helper import getRequirementsUrl
from ..setup.helper import showSetup

from ..oauth20.oauth2core import getOAuth2UserName

from ..oauth20.oauth2tool import showOAuth2

import traceback


class OptionsManager(unohelper.Base):
    def __init__(self, ctx, window, logger):
        self._ctx = ctx
        self._logger = logger
        self._state = None
        self._checker = None
        self._disposed = False
        self._model = OptionsModel(ctx)
        self._view = OptionsView(ctx, window)
        self._restart = Restart(self.onRestartChanged)
        self._logmanager = LogManager(ctx, self._view.getFrame(), self._restart)
        self._setup = SetupManager(ctx, self._view.getSetup(), SetupHandler(self), self._model.getConfig())
        self._listener = OptionsListener(self)
        window.addEventListener(self._listener)
        SetupJob.addObserver(self.onSetupClosed)
        self._loadView(self.init)
        self._view.getLayout().addLayout(self._logmanager.getLayout()).addLayout(self._setup.getLayout())
        self._logger.logr(INFO, 20101)

# OptionsManager callback methods
    def init(self, state):
        self._checker = None
        if self._disposed:
            return
        self._state = state
        self._logmanager.init()
        self._setup.init()
        self._view.initView(*self._model.getInitData(state, self._restart.needed))
        self._logger.logr(INFO, 20201)

    def refresh(self, state):
        self._checker = None
        if self._disposed:
            return
        self._state = state
        self._view.refreshView(*self._model.getRefreshData(state, self._restart.needed))

    def onRestartChanged(self, needed: bool):
        if self._disposed or self._state is None:
            return
        self._view.refreshView(*self._model.getRefreshData(self._state, needed))

    def onSetupClosed(self, state=None):
        if self._disposed:
            return
        if state:
            self.refresh(state)
        else:
            self._loadView(self.refresh)

    def dispatchFinished(self, notification):
        if self._disposed:
            return
        if notification.Result:
            self.refresh(SetupState(*notification.Result))
        else:
            self._loadView(self.refresh)

    def dispose(self, window):
        if self._disposed:
            return
        self._disposed = True
        SetupJob.removeObserver(self.onSetupClosed)
        self._restart.dispose()
        self._setup.dispose()
        self._logmanager.dispose()
        self._view.dispose()
        window.removeEventListener(self._listener)

# OptionsManager setter methods
    def connect(self):
        user = url = ''
        try:
            url = self._view.getUrl()
            if url != '':
                message = self._model.getProviderName(url)
                user = getOAuth2UserName(self._ctx, self, url, message)
            readonly = user and url
            parent = self._view.getWindow()
            close = self._view.getAutoClose()
            showOAuth2(self._ctx, Url=url, User=user, ReadOnly=readonly, Parent=parent, Close=close)
            self._logger.logr(INFO, 20401, user, url)
        except Exception as e:
            print("OptionsManager.connect() ERROR: %s - %s" % (e, traceback.format_exc()))
            self._logger.logr(SEVERE, 20402, user, url, e.__class__.__name__, traceback.format_exc())

    def showSetup(self):
        mode = self._setup.getSetupMode()
        showSetup(self._ctx, Dispatch=DispatchListener(self), Mode=mode)

    def showEditor(self):
        showEditor(self._ctx, validator=validateRequirements, Parent=self._view.getWindow(), Url=getRequirementsUrl(self._ctx))

# OptionsManager methods called by OptionsHandler
    def loadSetting(self):
        self._restart.reset()
        self._loadView(self.init)

    def saveSetting(self):
        if self._checker:
            self._checker.cancel()
        changed = self._setup.saveSetting()
        changed |= self._model.saveSetting(*self._view.getViewData())
        changed |= self._logmanager.saveSetting()
        self._restart.commit()
        self._logger.logr(INFO, 20301 + int(changed))

# OptionsManager private methods
    def _loadView(self, callback):
        if self._disposed:
            return
        if self._checker:
            self._checker.cancel()
        mode = self._setup.getSetupMode()
        self._checker = SetupCheck(self._ctx, callback, python=True, mode=mode)
        self._checker.start()
