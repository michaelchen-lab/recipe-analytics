"""Local preview of the project site.

GitHub Pages builds this folder with Jekyll. Ruby is not installed on this
machine, so this script renders README.md and serves the assets folder.
Edit README.md, then refresh the browser.

    python serve.py
"""
import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <style>
    body {{ margin: 0; background: #2b2b2b; color: #222; font-family: Georgia, "Times New Roman", serif; }}
    header {{ background: #1f1f1f; color: #fff; padding: 2.2rem 1.5rem 1.4rem; }}
    header p {{ margin: 0.3rem 0 0; color: #bbb; }}
    main {{ max-width: 860px; margin: 0 auto; background: #fff; padding: 2rem 2.2rem 4rem; }}
    h1, h2, h3 {{ font-family: "Segoe UI", Helvetica, Arial, sans-serif; }}
    h1 {{ font-size: 2rem; margin-top: 0; }}
    h2 {{ margin-top: 2.2rem; border-bottom: 1px solid #ddd; padding-bottom: 0.3rem; }}
    table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; font-size: 0.95rem; }}
    th, td {{ border: 1px solid #ddd; padding: 0.4rem 0.55rem; text-align: left; vertical-align: top; }}
    th {{ background: #f4f4f4; }}
    iframe {{ width: 100%; border: 1px solid #ddd; margin: 0.5rem 0 1rem; }}
    code {{ background: #f4f4f4; padding: 0.1rem 0.3rem; }}
    a {{ color: #1a5276; }}
  </style>
</head>
<body>
  <header>
    <strong>recipe-analytics</strong>
    <p>Local preview. The published site uses the Slate theme.</p>
  </header>
  <main>
    {body}
  </main>
</body>
</html>
"""


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            text = (ROOT / "README.md").read_text(encoding="utf-8")
            body = markdown.markdown(text, extensions=["tables", "fenced_code", "attr_list"])
            title = "Recipes and Ratings Analytics"
            for line in text.splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            page = PAGE.format(title=title, body=body).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
            return
        super().do_GET()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=4000)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Preview at http://127.0.0.1:{args.port}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
