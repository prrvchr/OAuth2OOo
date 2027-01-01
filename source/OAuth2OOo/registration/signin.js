/*
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-26 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   This Source Code Form is subject to the terms of the Mozilla Public              ║
║   License, v. 2.0. If a copy of the MPL was not distributed with this              ║
║   file, You can obtain one at https://mozilla.org/MPL/2.0/.                        ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
*/

import { getParameter } from './script.js';

document.getElementById('user').textContent = getParameter('user', '');

const rawUrl = getParameter('url', '');
const button = document.getElementById('button');

if (rawUrl && button) {
    try {
        const parsedUrl = new URL(rawUrl);

        // Verify that the protocol is HTTPS and that the domain name is google.com
        if (parsedUrl.protocol === 'https:' && parsedUrl.hostname === 'google.com') {
            button.addEventListener('click', () => {
                window.location.assign(parsedUrl.href);
            });
        }
    } catch (e) {
        // Invalid URL ignored
    }
}
