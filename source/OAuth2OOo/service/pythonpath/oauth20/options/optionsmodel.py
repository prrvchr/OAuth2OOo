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

from ..config.configuration import State

from ..model.basemodel import BaseModel

from ..model.helper import getProviderName


class OptionsModel(BaseModel):
    def __init__(self, ctx):
        super(OptionsModel, self).__init__(ctx)

    @property
    def _connect(self):
        return self._config.getByName('ConnectTimeout')

    @_connect.setter
    def _connect(self, connect):
        self._config.replaceByName('ConnectTimeout', connect)

    @property
    def _read(self):
        return self._config.getByName('ReadTimeout')

    @_read.setter
    def _read(self, read):
        self._config.replaceByName('ReadTimeout', read)

    @property
    def _handler(self):
        return self._config.getByName('HandlerTimeout')

    @_handler.setter
    def _handler(self, handler):
        self._config.replaceByName('HandlerTimeout', handler)

    def getConfig(self):
        return self._config

    def getInitData(self, state, restart):
        return self._connect, self._read, self._handler, self.UrlList, *self.getRefreshData(state, restart)

    def getRefreshData(self, state, restart):
        code = State.RESTART if state.code == State.OK and restart else state.code
        return state, *state.getMessageUrl(self._ctx, code)

    def getProviderName(self, url):
        return getProviderName(self._config, url)

    def saveSetting(self, connect, read, handler):
        if connect != self._connect:
            self._connect = connect
        if read != self._read:
            self._read = read
        if handler != self._handler:
            self._handler = handler
        return self.commit()
