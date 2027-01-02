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

from .helper import getProviderName
from .helper import isEmailValid

from ..unotool.helper import getStringResource

from ..configuration import g_identifier


class HandlerModel(TokenModel):
    def __init__(self, ctx):
        super().__init__(ctx)
        self._resolver = getStringResource(ctx, g_identifier, 'dialogs', 'UserDialog')
        self._resources = {'UserTitle': 'UserDialog.Title',
                           'UserLabel': 'UserDialog.Label1.Label'}

    def getUserData(self, url, msg):
        provider = getProviderName(self._config, url)
        title = self._getUserTitle(provider)
        label = self._getUserLabel(msg)
        return title, label

    def isEmailValid(self, email):
        return isEmailValid(email)

    def _getUserTitle(self, provider):
        resource = self._resources.get('UserTitle')
        return self._resolver.resolveString(resource) % provider

    def _getUserLabel(self, msg):
        resource = self._resources.get('UserLabel')
        return self._resolver.resolveString(resource) % msg
