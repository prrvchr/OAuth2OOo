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

from com.sun.star.awt import Size

from ..unotool.layout import Layout

from ..unotool.listener import LinkListener

from ..unotool.sublayout import SubLayout


class OptionsView():
    def __init__(self, ctx, window):
        self._window = window
        self._link = LinkListener(ctx, self._getLabel())
        self._layout = SubLayout(Layout(window, size=Size(279, 270), **self._getLayouts()))
        window.addWindowListener(self._layout)

# OptionsView public setter methods
    def dispose(self):
        if self._layout:
            self._layout.dispose()
            self._layout = None
        if self._link:
            self._link.dispose()
            self._link = None

    def initView(self, connect, read, handler, urls, state, label, url):
        self._getConnectTimeout().setValue(connect)
        self._getReadTimeout().setValue(read)
        self._getHandlerTimeout().setValue(handler)
        self._getUrls().Model.StringItemList = urls
        self.refreshView(state, label, url)

    def refreshView(self, state, label, url):
        self._setLabel(label, url)
        self._enableButtons(state)

# OptionsView public getter methods
    def getLayout(self):
        return self._layout

    def getFrame(self):
        return self._getFrame()

    def getSetup(self):
        return self._getSetup()

    def getWindow(self):
        return self._window

    def getUrl(self):
        return self._getUrls().getSelectedItem()

    def getAutoClose(self):
        return bool(self._getAutoClose().State)

    def getViewData(self):
        return self._getConnect(), self._getRead(), self._getHandler()

# OptionsView private methods
    def _getLayouts(self):
        return {'horizontals': self._getHorizontals(),
                'tops': self._getTops()}

    def _getHorizontals(self):
        yield self._getFrame()
        yield self._getSetup()
        for index in range(1, 3):
            yield self._getFixedLine(index)
        yield self._getUrls()
        yield self._getLabel()

    def _getTops(self):
        yield self._getWizardButton()
        yield self._getAutoClose()
        for index in range(1, 4):
            yield self._getNumericField(index)

    def _setLabel(self, label, url):
        self._getLabel().Model.Label = label
        self._link.setUrl(url)

    def _enableButtons(self, state):
        enabled = state.python and not state.restart
        self._getWizardButton().Model.Enabled = enabled

# OptionsView private getter methods
    def _getConnect(self):
        return int(self._getConnectTimeout().getValue())

    def _getRead(self):
        return int(self._getReadTimeout().getValue())

    def _getHandler(self):
        return int(self._getHandlerTimeout().getValue())

# OptionsView private getter control methods
    def _getFrame(self):
        return self._window.getControl('FrameControl1')

    def _getSetup(self):
        return self._window.getControl('FrameControl2')

    def _getFixedLine(self, index):
        return self._window.getControl(f'FixedLine{index}')

    def _getUrls(self):
        return self._window.getControl('ListBox1')

    def _getAutoClose(self):
        return self._window.getControl('CheckBox1')

    def _getConnectTimeout(self):
        return self._window.getControl('NumericField1')

    def _getReadTimeout(self):
        return self._window.getControl('NumericField2')

    def _getHandlerTimeout(self):
        return self._window.getControl('NumericField3')

    def _getWizardButton(self):
        return self._window.getControl('CommandButton1')

    def _getNumericField(self, index):
        return self._window.getControl(f'NumericField{index}')

    def _getLabel(self):
        return self._window.getControl('Label5')
