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

from .tokenmodel import TokenModel

from ..logger.helper import getLogger

from ..configuration import g_defaultlog
from ..configuration import g_basename


class OAuth2Model(TokenModel):
    def __init__(self, ctx, url, user, parent=None):
        super().__init__(ctx, url, user, parent)
        self._logger = getLogger(ctx, g_defaultlog, g_basename)

    @property
    def User(self):
        return self._user

    @property
    def Url(self):
        return self._url

    @property
    def Provider(self):
        return self._provider

    def isRegisteredUrl(self, url):
        return url in self.UrlList
