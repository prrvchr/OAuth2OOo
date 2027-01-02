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

import traceback

from ..config.configuration import State

try:
    import validators
except TypeError as e:
    print("model.helper TypeError ERROR: %s" % traceback.format_exc())
    State.restart = True
except Exception as e:
    print("model.helper Exception ERROR: %s" % traceback.format_exc())
    State.restart = True


def isEmailValid(email):
    if validators.email(email):
        return True
    return False


# Get the Provider name from an Url
def getProviderName(config, url):
    provider = ''
    if config.getByName('Urls').hasByName(url):
        scope = config.getByName('Urls').getByName(url).getByName('Scope')
        if config.getByName('Scopes').hasByName(scope):
            provider = config.getByName('Scopes').getByName(scope).getByName('Provider')
    return provider


def isAuthorized(urls, scopes, providers, url, user):
    if urls.hasByName(url):
        scope = urls.getByName(url).getByName('Scope')
        if scopes.hasByName(scope):
            provider = scopes.getByName(scope).getByName('Provider')
            return isUserAuthorized(scopes, providers, scope, provider, user)
    return False


def isUserAuthorized(scopes, providers, scope, provider, user):
    if providers.hasByName(provider):
        users = providers.getByName(provider).getByName('Users')
        if users.hasByName(user):
            values = users.getByName(user).getByName('Scopes')
            if scopes.hasByName(scope):
                for s in scopes.getByName(scope).getByName('Values'):
                    if s not in values:
                        return False
                return True
    return False
