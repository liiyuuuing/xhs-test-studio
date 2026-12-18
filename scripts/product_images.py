"""Export the three seller images with a local Chromium browser and no pip packages."""

import os
import secrets
import shutil
import struct
import subprocess
import tempfile
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


SIZE = (1080, 1440)
LIMIT = 3_000_000  # Strictly below the electronic resources category's 3M limit.


def browser_path():
    override = os.environ.get("XHS_BROWSER")
    if override:
        if not Path(override).is_file():
            raise ValueError("XHS_BROWSER 应填写 Chrome、Edge 或 Chromium 可执行文件的完整路径")
        return override
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                 "microsoft-edge", "msedge", "chrome"):
        executable = shutil.which(name)
        if executable:
            return executable
    candidates = []
    for root in (Path("/Applications"), Path.home() / "Applications"):
        for app in ("Google Chrome", "Microsoft Edge", "Chromium"):
            candidates.append(root / f"{app}.app/Contents/MacOS/{app}")
    for key in ("LOCALAPPDATA", "PROGRAMFILES", "PROGRAMFILES(X86)"):
        if os.environ.get(key):
            root = Path(os.environ[key])
            candidates.extend([root / "Google/Chrome/Application/chrome.exe",
                               root / "Microsoft/Edge/Application/msedge.exe"])
    for path in candidates:
        if path.is_file():
            return str(path)
    raise ValueError("生成主图需要本机 Chrome、Edge 或 Chromium。可用 XHS_BROWSER 指定可执行文件路径。")


@contextmanager
def layout_url(markup):
    """Serve only the in-memory layout, never the project directory or the buyer's code."""
    body = markup.encode("utf-8")
    route = "/" + secrets.token_urlsafe(24)

    class Layout(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.partition("?")[0] != route:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Layout) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}{route}"
        finally:
            server.shutdown()
            thread.join()


def validate_png(data):
    if not (data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            and data.endswith(b"IEND\xaeB\x60\x82") and len(data) > 32):
        raise ValueError("主图不是完整 PNG 图片")
    if struct.unpack_from(">II", data, 16) != SIZE:
        raise ValueError("主图须为 1080×1440 像素")


def export_images(markup):
    browser = browser_path()
    files = {}
    with tempfile.TemporaryDirectory() as workspace, layout_url(markup) as url:
        base = Path(workspace)
        command = [browser, "--headless", "--no-first-run", "--no-default-browser-check",
                   "--disable-background-networking", "--disable-extensions", "--disable-sync",
                   "--disable-component-update", "--no-proxy-server", "--hide-scrollbars",
                   "--force-device-scale-factor=1", f"--window-size={SIZE[0]},{SIZE[1]}",
                   f"--user-data-dir={base / 'profile'}", "--dump-dom"]
        for number in (1, 2, 3):
            name = f"主图-{number}.png"
            # Only retry a large artwork layer. Text and charts stay at native resolution.
            for art_width in (0, 810, 540):
                path = base / f"cover-{number}-{art_width}.png"
                target = f"{url}?art={art_width}#cover-{number}"
                try:
                    result = subprocess.run(
                        [*command, f"--screenshot={path}", target],
                        capture_output=True, timeout=50, stdin=subprocess.DEVNULL)
                except subprocess.TimeoutExpired as error:
                    raise ValueError(f"{name} 导出超时，请检查本机浏览器") from error
                marker = f'data-exported="cover-{number}"'.encode()
                if result.returncode or not path.is_file() or marker not in result.stdout[:512]:
                    raise ValueError(f"{name} 未通过渲染检查，请核对文字长度、主视觉与浏览器版本")
                data = path.read_bytes()
                validate_png(data)
                if len(data) < LIMIT:
                    files[name] = data
                    break
                if number != 1:
                    raise ValueError(f"{name} 过大，请精简该页内容")
            else:
                raise ValueError(f"{name} 仍超过大小限制，请压缩主视觉后重试")
    return files
