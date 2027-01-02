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

from ..unotool.helper import getConfiguration

from ..configuration import g_identifier


class BaseModel():
    def __init__(self, ctx):
        self._ctx = ctx
        self._config = getConfiguration(ctx, g_identifier, True)

    @property
    def Timeout(self):
        connect = self._config.getByName('ConnectTimeout')
        read = self._config.getByName('ReadTimeout')
        return connect, read

    @property
    def UrlList(self):
        return self._config.getByName('Urls').ElementNames

    def commit(self):
        if self._config.hasPendingChanges():
            self._config.commitChanges()
            return True
        return False
