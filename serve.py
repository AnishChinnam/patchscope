from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path
import json, os
from infer import respond

PORT = 8761


class Server(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="public", **kwargs)

    def do_POST(self):
        origin = "http://127.0.0.1:" + str(PORT)
        if (
            self.path != "/api/run"
            or self.headers.get("Origin") != origin
            or self.headers.get("Host") != origin[7:]
            or self.headers.get_content_type() != "application/json"
        ):
            return self.send_error(403)
        try:
            n = int(self.headers["Content-Length"])
            if not 1 <= n <= 32768:
                raise ValueError()
            data = json.dumps(respond(json.loads(self.rfile.read(n)))).encode()
        except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
            return self.send_error(400)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    HTTPServer(("127.0.0.1", PORT), Server).serve_forever()
