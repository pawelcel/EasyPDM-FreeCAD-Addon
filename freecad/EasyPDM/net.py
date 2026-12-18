# The one place the add-on opens a URL. urllib's urlopen also accepts file:// and other schemes;
# every request here goes to the EasyPDM server address the user typed in, so anything that is
# not http or https is refused before it is opened (Bandit B310, as the Addon Index scans).
#
# Called on FreeCAD's GUI thread, the request runs on a worker thread instead, and the GUI thread
# keeps the window painting until it is back: a slow server or a large download no longer leaves
# FreeCAD "not responding". Input is held back meanwhile (ExcludeUserInputEvents), so nobody can
# start a second command halfway through the first -- every caller still gets its answer in
# order, as before, and none of them had to change. The whole response is read on the worker
# thread: the callers read it whole anyway (resp.read()), and reading it is what takes the time
# on a large file. Off the GUI thread (FreeCADCmd, scripts) the request runs where it is.

import io
import threading
from urllib import error, request
from urllib.parse import urlsplit


def _open(req, timeout):
    url = req.full_url if isinstance(req, request.Request) else str(req)
    scheme = urlsplit(url).scheme.lower()
    if scheme not in ("http", "https"):
        raise ValueError("EasyPDM: refusing to open a %s:// address: %s" % (scheme or "relative", url))
    # Audited: only http and https reach this point, checked just above (added nosec B310)
    return request.urlopen(req, timeout=timeout)  # nosec B310


class _Response(io.BytesIO):
    """The read response, with what the callers use of urllib's: status, headers, geturl(),
    getcode(), read(), and `with`."""

    def __init__(self, status, headers, url, body):
        super().__init__(body)
        self.status = self.code = status
        self.headers = headers
        self.url = url

    def getcode(self):
        return self.status

    def geturl(self):
        return self.url


def _qt():
    """QtCore and QtWidgets when this is FreeCAD's GUI thread, else None."""
    try:
        from PySide import QtCore, QtWidgets
    except Exception:
        return None
    app = QtWidgets.QApplication.instance()
    if app is None or QtCore.QThread.currentThread() != app.thread():
        return None
    return QtCore, QtWidgets


# Requests now in flight on the GUI thread. Timers still fire while one waits (only input is held
# back), so code run by a timer that would start a request of its own -- the panel following the
# active document -- asks busy() first and waits for its next tick.
_in_flight = 0


def busy():
    """Whether a request is running on the GUI thread's behalf right now."""
    return _in_flight > 0


def _wait(thread, qt):
    QtCore, QtWidgets = qt
    flags = getattr(QtCore.QEventLoop, "ProcessEventsFlag", QtCore.QEventLoop)
    exclude_input = flags.ExcludeUserInputEvents
    cursor = getattr(QtCore.Qt, "CursorShape", QtCore.Qt).BusyCursor
    QtWidgets.QApplication.setOverrideCursor(cursor)
    try:
        while thread.is_alive():
            QtWidgets.QApplication.processEvents(exclude_input, 50)
            thread.join(0.03)
    finally:
        QtWidgets.QApplication.restoreOverrideCursor()


def urlopen(req, timeout):
    """urllib.request.urlopen for http(s) only; `req` is a Request or a URL string. On the GUI
    thread the request runs on a worker thread (see above) and its response comes back read."""
    qt = _qt()
    if qt is None:
        return _open(req, timeout)

    result = {}

    def work():
        try:
            with _open(req, timeout) as resp:
                result["response"] = _Response(resp.status, resp.headers, resp.geturl(), resp.read())
        except error.HTTPError as e:
            # Its body is read here too, so the caller's e.read() touches no socket.
            try:
                body = e.read()
            except Exception:
                body = b""
            result["error"] = error.HTTPError(e.url, e.code, e.msg, e.hdrs, io.BytesIO(body))
        except BaseException as e:  # handed to the caller, as if raised there
            result["error"] = e

    global _in_flight
    thread = threading.Thread(target=work, name="EasyPDM request", daemon=True)
    thread.start()
    _in_flight += 1
    try:
        _wait(thread, qt)
    finally:
        _in_flight -= 1
    if "error" in result:
        raise result["error"]
    return result["response"]
