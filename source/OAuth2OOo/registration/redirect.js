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

const rawState = getParameter('state', 'http://localhost:8080');

try {
    const parsedUrl = new URL(rawState);

    // Only allows redirection to the local LibreOffice server (localhost or 127.0.0.1)
    const isLocalhost = parsedUrl.hostname === 'localhost' || parsedUrl.hostname === '127.0.0.1';
    const isHttp = parsedUrl.protocol === 'http:' || parsedUrl.protocol === 'https:';

    if (isHttp && isLocalhost) {
        // Add the OAuth2 return parameters (?code=...&state=...) in a clean way
        const currentParams = new URLSearchParams(window.location.search);
        currentParams.forEach((value, key) => {
            parsedUrl.searchParams.set(key, value);
        });

        window.location.replace(parsedUrl.href);
    }
} catch (e) {
    // Invalid URL ignored
}
