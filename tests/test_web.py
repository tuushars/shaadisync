"""Integration tests for the exact single-origin Lambda deployment package."""
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import shutil

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"backend"))
import web_handler

class WebHandlerTest(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.original=web_handler.FRONTEND
        shutil.copytree(ROOT/"frontend",Path(self.tmp.name)/"frontend")
        web_handler.FRONTEND=Path(self.tmp.name)/"frontend"
    def tearDown(self):
        web_handler.FRONTEND=self.original
        self.tmp.cleanup()
    def call(self,method,path,payload=None):
        return web_handler.lambda_handler({"requestContext":{"http":{"method":method}},"rawPath":path,"body":json.dumps(payload) if payload is not None else None},None)
    def test_assets(self):
        for path in web_handler.ASSETS:
            result=self.call("GET",path)
            self.assertEqual(result["statusCode"],200)
            self.assertTrue(result["body"])
            self.assertIn("Content-Security-Policy",result["headers"])
    def test_private_source_not_served(self):
        for path in ["/solver.py","/../solver.py","/backend/web_handler.py","/src/preview-solver.js"]:
            self.assertEqual(self.call("GET",path)["statusCode"],404)
    def test_solver_api(self):
        result=self.call("POST","/api/optimize",{"guests":[{"id":"a","wheelchair":True},{"id":"b"}],"tables":[{"id":"t","capacity":2,"accessible":True}],"separations":[["a","b"]]})
        self.assertEqual(result["statusCode"],200)
        self.assertEqual(len(json.loads(result["body"])["unassigned"]),1)
    def test_invalid_payload(self):
        for p in [[],{},{"guests":[{"id":"a","wheelchair":"false"}],"tables":[{"id":"t","capacity":2}]},{"guests":[{"id":"a"}],"tables":[{"id":"t","capacity":0}]},{"guests":[{"id":"a"}],"tables":[{"id":"t","capacity":2}],"separations":[{"id":"a"}]}]:
            self.assertEqual(self.call("POST","/api/optimize",p)["statusCode"],400)
    def test_method(self):
        self.assertEqual(self.call("DELETE","/api/optimize")["statusCode"],404)
    def test_head(self):
        response=self.call("HEAD","/")
        self.assertEqual(response["statusCode"],200);self.assertEqual(response["body"],"")
