"""Dependency-free HTTP adapter exposing the intentionally defective domain API."""
from __future__ import annotations

import importlib.util
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

spec = importlib.util.spec_from_file_location("sample_domain", Path(__file__).with_name("app.py"))
domain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(domain)


class Handler(BaseHTTPRequestHandler):
    def respond(self, status: int, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        if length < 0 or length > 1024*1024:
            raise ValueError("invalid request size")
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        path = urlsplit(self.path)
        query = parse_qs(path.query)
        try:
            if path.path.startswith("/customers/"):
                status, data = domain.get_customer(int(path.path.split("/")[-1]))
            elif path.path == "/products":
                status, data = 200, domain.list_products(int(query.get("page", ["1"])[0]),
                                                        int(query.get("page_size", ["2"])[0]))
            elif path.path == "/health":
                status, data = 200, {"status": "ok"}
            else:
                status, data = 404, {"error": "not_found"}
            self.respond(status, data)
        except (ValueError, TypeError, KeyError):
            self.respond(400, {"error": "bad_request"})

    def do_POST(self):
        try:
            body = self.read_json()
            if not isinstance(body, dict):
                raise ValueError("JSON object required")
            path = urlsplit(self.path).path
            if path == "/emails/normalize":
                status, data = 200, {"email": domain.normalize_email(body["email"])}
            elif path == "/transfers":
                status, data = domain.transfer(int(body["source_id"]), int(body["target_id"]), int(body["amount"]))
            elif path == "/inventory/reserve":
                status, data = domain.reserve_inventory(body["sku"], int(body["quantity"]))
            elif path == "/authorize":
                status, data = domain.authorize_admin(body["roles"]), {"authorized": domain.authorize_admin(body["roles"]) == 200}
            elif path == "/payments":
                status, data = domain.create_payment(body["idempotency_key"], int(body["amount"]))
            elif path == "/accounts/update":
                status, data = domain.update_account(int(body["account_id"]), int(body["expected_version"]), body["name"])
            elif path == "/orders":
                status, data = domain.place_order(body["order_id"], body["sku"], int(body["quantity"]), lambda _: None)
            else:
                status, data = 404, {"error": "not_found"}
            self.respond(status, data)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError):
            self.respond(400, {"error": "bad_request"})


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8080)
    args = p.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Listening on http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
