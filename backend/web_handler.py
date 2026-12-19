"""Single-origin Lambda Function URL web app and optimizer for console deployment."""
import base64
import json
from pathlib import Path
from solver import solve

FRONTEND = Path(__file__).parent / "frontend"
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/config.js": ("config.js", "text/javascript; charset=utf-8"),
    "/src/app.js": ("src/app.js", "text/javascript; charset=utf-8"),
    "/src/demo.js": ("src/demo.js", "text/javascript; charset=utf-8"),
    "/sample-guests.csv": ("sample-guests.csv", "text/csv; charset=utf-8"),
}
def response(status, body, content_type="application/json", cache="no-store"):
    return {"statusCode": status, "headers": {
        "Content-Type": content_type, "Cache-Control": cache,
        "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer",
        "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'",
    }, "body": body}

def lambda_handler(event, context):
    http = event.get("requestContext", {}).get("http", {})
    method, path = http.get("method", "GET"), event.get("rawPath", "/")
    if method in ("GET", "HEAD") and path in ASSETS:
        filename, content_type = ASSETS[path]
        body = (FRONTEND / filename).read_text(encoding="utf-8") if method == "GET" else ""
        return response(200, body, content_type)
    if method == "POST" and path == "/api/optimize":
        try:
            body = event.get("body") or ""
            if len(body) > 2_000_000:
                return response(413, json.dumps({"error": "Request too large"}))
            if event.get("isBase64Encoded"):
                body = base64.b64decode(body, validate=True).decode("utf-8")
            payload = json.loads(body)
            if not isinstance(payload, dict):
                raise ValueError("Payload must be a JSON object.")
            return response(200, json.dumps(solve(payload)))
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
            return response(400, json.dumps({"error": str(exc)}))
    return response(404, json.dumps({"error": "Not found"}))
