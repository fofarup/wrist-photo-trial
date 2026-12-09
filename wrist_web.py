import argparse
import base64
import io
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image, ImageOps

from wrist_landmarks import WristLandmarker


MAX_UPLOAD = 16 * 1024 * 1024
PAGE = Path(__file__).with_name("wrist_web.html")


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, content_type, body, message=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if message:
            self.send_header("X-Wrist-Result", base64.b64encode(message.encode()).decode("ascii"))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.reply(200, "text/html; charset=utf-8", PAGE.read_bytes())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/recognize":
            self.send_error(404)
            return
        expected_origin = f"http://127.0.0.1:{self.server.server_port}"
        if self.headers.get("Origin") != expected_origin:
            self.send_error(403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_UPLOAD:
                raise ValueError
            with Image.open(io.BytesIO(self.rfile.read(length))) as photo:
                if photo.format not in {"JPEG", "PNG", "WEBP"} or photo.width * photo.height > 40_000_000:
                    raise ValueError
                image = ImageOps.exif_transpose(photo).convert("RGB")
        except (OSError, ValueError, Image.DecompressionBombError):
            message = "请选择可打开的 JPG、PNG 或 WebP 照片，大小不超过 16 MB、4000 万像素。"
            self.reply(400, "text/plain; charset=utf-8", message.encode())
            return
        try:
            image, message = self.server.landmarker.mark(
                image, self.headers.get("X-Palm-Visible") == "1"
            )
        except (OSError, ValueError, RuntimeError) as error:
            self.reply(500, "text/plain; charset=utf-8", f"识别失败。{error}".encode())
            return
        with io.BytesIO() as result:
            image.save(result, format="PNG")
            self.reply(200, "image/png", result.getvalue(), message)


def main():
    parser = argparse.ArgumentParser(description="Start the local wrist recognition page.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.landmarker = WristLandmarker()
        url = f"http://127.0.0.1:{server.server_port}"
        print(f"Open {url}", flush=True)
        if args.open_browser:
            threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.landmarker.close()


if __name__ == "__main__":
    main()
