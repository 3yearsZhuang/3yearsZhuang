"""Preview only the exported project directory on loopback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

if __name__ == "__main__":
    site = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "docs"
    if not (site / "index.html").is_file():
        raise SystemExit("Missing static index.html")
    with TemporaryDirectory() as root:
        mount = Path(root, "3yearsZhuang")
        mount.symlink_to(site.resolve(), target_is_directory=True)
        handler = partial(SimpleHTTPRequestHandler, directory=root)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            print(f"http://127.0.0.1:{server.server_port}/{mount.name}/", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
