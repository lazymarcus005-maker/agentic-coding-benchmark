"""HTTP smoke tests against the real HTTP adapter (baseline-safe checks)."""
import importlib.util
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

SERVER_PATH=Path(__file__).resolve().parents[1]/"applications/sample-api/server.py"
spec=importlib.util.spec_from_file_location("benchmark_http",SERVER_PATH)
http=importlib.util.module_from_spec(spec)
spec.loader.exec_module(http)

class HttpApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),http.Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.base=f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def request(self,path,body=None):
        data=None if body is None else json.dumps(body).encode()
        req=Request(self.base+path,data=data,headers={"Content-Type":"application/json"})
        with urlopen(req,timeout=5) as response:
            return response.status,json.loads(response.read())

    def test_health(self):
        self.assertEqual(self.request("/health")[1]["status"],"ok")

    def test_known_customer(self):
        status,data=self.request("/customers/1")
        self.assertEqual(status,200)
        self.assertEqual(data["name"],"Ada")

    def test_products_page_two(self):
        status,data=self.request("/products?page=2&page_size=2")
        self.assertEqual(status,200)
        self.assertEqual([p["id"] for p in data],[3,4])

    def test_authorized_admin(self):
        status,data=self.request("/authorize",{"roles":["admin"]})
        self.assertEqual(status,200)
        self.assertTrue(data["authorized"])
