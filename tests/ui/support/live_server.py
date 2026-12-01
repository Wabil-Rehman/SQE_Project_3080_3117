"""LiveServer: runs the microblog Flask app on localhost in a background thread."""
import threading

from werkzeug.serving import make_server


class LiveServer:

    def __init__(self, app, host="127.0.0.1", port=0):
        # port=0 lets the OS pick a free port, so parallel runs never clash.
        self._server = make_server(host, port, app, threaded=True)
        self._thread = threading.Thread(target=self._server.serve_forever,
                                        name="microblog-live-server", daemon=True)
        self.host = host
        self.port = self._server.server_port

    @property
    def url(self):
        return f"http://{self.host}:{self.port}"

    def start(self):
        self._thread.start()
        return self

    def stop(self):
        self._server.shutdown()
        self._thread.join(timeout=5)
