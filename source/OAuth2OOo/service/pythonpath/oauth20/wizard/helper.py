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
import uno

from com.sun.star.ui.dialogs.ExecutableDialogResults import OK

from com.sun.star.frame.DispatchResultState import SUCCESS
from com.sun.star.frame.DispatchResultState import FAILURE

from .pages.wizardcontroller import WizardController

from .wizard import Wizard

from ..unotool.helper import createService
from ..unotool.helper import getConfiguration

from ..configuration import g_wizard_paths
from ..configuration import g_wizard_page
from ..configuration import g_identifier


def showOAuth2Wizard(ctx, **kwargs):
    state = FAILURE
    result = ()
    unowizard = getConfiguration(ctx, g_identifier).getByName('UnoWizard')
    if unowizard:
        wizard = createService(ctx, 'com.sun.star.ui.dialogs.Wizard')
    else:
        wizard = Wizard(ctx, g_wizard_page, **kwargs)
    controller = WizardController(ctx, wizard, **kwargs)
    if unowizard:
        arguments = ((uno.Any('[][]short', g_wizard_paths), controller), )
        uno.invoke(wizard, 'initialize', arguments)
    else:
        arguments = (g_wizard_paths, controller)
        wizard.initialize(arguments)
    if wizard.execute() == OK:
        state = SUCCESS
        result = (controller.Url, controller.User, controller.Token)
    if unowizard:
        wizard.DialogWindow.dispose()
    return state, result
