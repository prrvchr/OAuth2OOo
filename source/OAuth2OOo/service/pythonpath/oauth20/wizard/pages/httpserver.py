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

import uno

from com.sun.star.logging.LogLevel import INFO
from com.sun.star.logging.LogLevel import SEVERE

from com.sun.star.connection import AlreadyAcceptingException
from com.sun.star.connection import ConnectionSetupException
from com.sun.star.lang import IllegalArgumentException
from com.sun.star.io import IOException

from ...unotool.helper import createService
from ...unotool.helper import getPropertyValueSet

from ...logger.helper import getLogger

from ...configuration import g_defaultlog
from ...configuration import g_errorlog
from ...configuration import g_basename

try:
    from requests.compat import unquote_plus
    from requests.compat import urlencode
except Exception as e:
    pass

from threading import Thread
from timeit import default_timer as timer
import traceback


class WatchDog(Thread):
    def __init__(self, ctx, server, progress, caller, scopes, provider, user, timeout, lock):
        Thread.__init__(self)
        self._ctx = ctx
        self._server = server
        self._progress = progress
        self._caller = caller
        self._scopes = scopes
        self._provider = provider
        self._user = user
        self._timeout = timeout
        self._lock = lock
        self._logger = getLogger(ctx, g_defaultlog, g_basename)
        self._callback = createService(ctx, "com.sun.star.awt.AsyncCallback")
        self._end = 0
        # TODO Time in seconds between two refreshes
        self._wait = 1

    def run(self):
        start = now = timer()
        self._end = start + self._timeout
        with self._lock:
            while now < self._end and self._server.is_alive():
                value = min(self._timeout, int(now - start))
                if self._end != 0:
                    self._progress(value)
                self._lock.wait(self._wait)
                now = timer()
            if self._server.is_alive():
                self._server.stopAccepting()
                self._server.join()
            if self._end != 0:
                self._progress(self._timeout)
                code, error = self._server.getResults()
                data = getPropertyValueSet({'scopes': self._scopes, 'provider': self._provider,
                                            'user': self._user, 'code': code, 'error': error})
                self._callback.addCallback(self._caller, data)
            self._lock.notifyAll()
            self._logger.logp(INFO, 'WatchDog', 'run()', "WatchDog Running ... Done")

    def cancel(self):
        if self._server.is_alive():
            self._end = 0

    def isRunning(self):
        return self._server.is_alive()


class Server(Thread):
    def __init__(self, ctx, user, url, provider, address, port, uuid, lock):
        Thread.__init__(self)
        self._ctx = ctx
        self._user = user
        self._url = url
        self._provider = provider
        self._address = address
        self._port = port
        self._uuid = uuid
        self._code = None
        self._error = 100
        self._logger = getLogger(ctx, g_defaultlog, g_basename)
        self._lock = lock
        self._acceptor = createService(ctx, 'com.sun.star.connection.Acceptor')

    def getResults(self):
        return self._code, self._error

    def stopAccepting(self):
        self._acceptor.stopAccepting()

    def run(self):
        connection = None
        try:
            argument = 'socket,host=%s,port=%s,tcpNoDelay=1' % (self._address, self._port)
            connection = self._acceptor.accept(argument)
        except AlreadyAcceptingException as e:
            msg = "Error: %s - %s" % (e, traceback.print_exc())
            getLogger(self._ctx, g_errorlog, g_basename).logp(SEVERE, 'Server', 'run()', msg)
        except ConnectionSetupException as e:
            msg = "Error: %s - %s" % (e, traceback.print_exc())
            getLogger(self._ctx, g_errorlog, g_basename).logp(SEVERE, 'Server', 'run()', msg)
        except IllegalArgumentException as e:
            msg = "Error: %s - %s" % (e, traceback.print_exc())
            getLogger(self._ctx, g_errorlog, g_basename).logp(SEVERE, 'Server', 'run()', msg)
        if connection:
            with self._lock:
                result = self._getResult(connection)
                location = self._getLocation(result)
                location += '?%s' % urlencode({'provider': self._provider, 'user': self._user})
                header = '''\
HTTP/1.1 302 Found
Location: %s
Connection: Closed

''' % location
                try:
                    connection.write(uno.ByteSequence(header.encode('utf8')))
                except IOException as e:
                    msg = "Error: %s - %s" % (e, traceback.print_exc())
                    getLogger(self._ctx, g_errorlog, g_basename).logp(SEVERE, 'Server', 'run()', msg)
                connection.flush()
                connection.close()
                self._acceptor.stopAccepting()
                self._lock.notifyAll()
                self._logger.logp(INFO, 'Server', 'run()', "Server Running ... Done")

# Server private getter methods
    def _getResult(self, connection):
        parameters = self._getParameters(connection)
        response = self._getResponse(parameters)
        if 'error' in response:
            self._error = self._getErrorCode(response['error'])
        elif 'code' in response:
            if 'state' not in response:
                self._error = 101
            elif response['state'] != self._uuid:
                self._error = 102
            else:
                self._code = response['code']
                self._error = None
                return True
        else:
            self._error = 103
        msg = 'Request response Error: %s - %s' % (parameters, response)
        getLogger(self._ctx, g_errorlog, g_basename).logp(SEVERE, 'Server', '_getResult()', msg)
        return False

    def _getLocation(self, result):
        basename = 'OAuth2Success' if result else 'OAuth2Error'
        return self._url % basename

    def _getParameters(self, connection):
        parameters = ''
        method, url, _ = self._getRequest(connection)
        headers = self._getHeaders(connection)
        if method == 'GET':
            parts = url.split('?')
            if len(parts) > 1:
                parameters = '?'.join(parts[1:]).strip()
        elif method == 'POST':
            length = self._getContentLength(headers)
            parameters = self._readString(connection, length).strip()
        return unquote_plus(parameters)

    def _getResponse(self, parameters):
        response = {}
        for parameter in parameters.split('&'):
            parts = parameter.split('=')
            if len(parts) > 1:
                name = parts[0].strip()
                value = '='.join(parts[1:]).strip()
                response[name] = value
        return response

    def _getRequest(self, connection):
        method, url, version = None, '/', 'HTTP/0.9'
        line = self._readLine(connection)
        parts = line.split(' ')
        if len(parts) > 1:
            method = parts[0].strip()
            url = parts[1].strip()
        if len(parts) > 2:
            version = parts[2].strip()
        return method, url, version

    def _getHeaders(self, connection):
        headers = {'Content-Length': 0}
        while True:
            line = self._readLine(connection)
            if not line:
                break
            parts = line.split(':')
            if len(parts) > 1:
                headers[parts[0].strip()] = ':'.join(parts[1:]).strip()
        return headers

    def _getContentLength(self, headers):
        return int(headers['Content-Length'])

    def _readString(self, connection, length):
        length, sequence = connection.read(None, length)
        return sequence.value.decode()

    def _readLine(self, connection, eol='\r\n'):
        line = ''
        while not line.endswith(eol):
            line += self._readString(connection, 1)
        return line.strip()

    def _getErrorCode(self, error):
        errors = {'access_denied': 201,
                  'invalid_request': 202,
                  'unauthorized_client': 203,
                  'unsupported_response_type': 204,
                  'invalid_scope': 205,
                  'server_error': 206,
                  'temporarily_unavailable': 207}
        return errors.get(error, 200)
