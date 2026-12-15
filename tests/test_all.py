import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import directory  # noqa: E402


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.rows = directory.public_products()

    def test_every_product_has_a_known_brand_type_and_date(self):
        for r in self.rows:
            self.assertIn(r["type"], directory.TYPES)
            self.assertRegex(r["price_checked"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertTrue(r["url"].startswith("https://"))

    def test_budget_filter_and_price_order(self):
        hits = directory.search(self.rows, max_price_usd=1000, limit=30)
        self.assertTrue(hits and all(h["price_usd"] <= 1000 for h in hits))
        self.assertEqual([h["price_usd"] for h in hits], sorted(h["price_usd"] for h in hits))

    def test_moves_filter(self):
        hits = directory.search(self.rows, moves=True, limit=30)
        names = {h["name"] for h in hits}
        self.assertEqual(names, {"Tennibot Partner V2", "AceiiLab A1", "Acemate S10", "Acemate S10 Pro"})

    def test_brand_and_model_queries(self):
        self.assertEqual({h["brand"] for h in directory.search(self.rows, brand="Pongbot", limit=30)}, {"pongbot"})
        self.assertEqual(directory.search(self.rows, query="tero pro")[0]["id"], "lumistar-tero-pro")
        self.assertEqual(directory.search(self.rows, query="no such thing"), [])

    def test_sport_filter(self):
        hits = directory.search(self.rows, sport="pickleball", limit=30)
        self.assertEqual({h["brand"] for h in hits}, {"pongbot", "tennibot"})


class AffiliateTests(unittest.TestCase):
    def test_no_links_means_plain_urls_and_no_disclosure(self):
        for r in directory.public_products():
            self.assertFalse(r["is_affiliate_link"])
            self.assertNotIn("disclosure", r)

    def test_template_is_applied_and_disclosure_added(self):
        aff = {"pongbot": {"link_template": "{url}?ref=abc", "code": "CODE5"}}
        with mock.patch.object(directory, "load", wraps=directory.load) as m:
            products, brands, meta, _ = directory.load()
            m.return_value = (products, brands, meta, aff)
            rows = directory.public_products()
        pong = [r for r in rows if r["brand"] == "pongbot"]
        self.assertTrue(all(r["is_affiliate_link"] and r["buy_url"].endswith("?ref=abc") and r["disclosure"] and r["coupon_code"] == "CODE5" for r in pong))
        self.assertTrue(all(not r["is_affiliate_link"] for r in rows if r["brand"] != "pongbot"))

    def test_commission_does_not_change_order(self):
        base = [r["id"] for r in directory.search(directory.public_products(), limit=30)]
        aff = {"acemate": {"link_template": "https://example.com/go", "code": "X"}}
        with mock.patch.object(directory, "load", wraps=directory.load) as m:
            products, brands, meta, _ = directory.load()
            m.return_value = (products, brands, meta, aff)
            after = [r["id"] for r in directory.search(directory.public_products(), limit=30)]
        self.assertEqual(base, after)

    def test_non_https_template_is_refused(self):
        with self.assertRaises(ValueError):
            directory.buy_link({"brand": "x", "url": "https://a.b/"}, {"x": {"link_template": "http://bad"}})


class McpTests(unittest.TestCase):
    def talk(self, *msgs):
        p = subprocess.run([sys.executable, "-B", str(ROOT / "mcp_server.py")], input="\n".join(json.dumps(m) for m in msgs) + "\n",
                           capture_output=True, text=True, timeout=20)
        self.assertEqual(p.stderr, "")
        return [json.loads(line) for line in p.stdout.splitlines()]

    def test_handshake_list_and_call(self):
        out = self.talk(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "search_ball_machines", "arguments": {"max_price_usd": 1000, "limit": 3}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "get_ball_machine", "arguments": {"id": "nope"}}},
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "bogus", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 6, "method": "nothing/here"})
        self.assertEqual([o["id"] for o in out], [1, 2, 3, 4, 5, 6])          # the notification got no reply
        self.assertEqual(out[0]["result"]["protocolVersion"], "2025-06-18")
        tools = out[1]["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, {"search_ball_machines", "get_ball_machine", "get_directory_info"})
        self.assertTrue(all(t["annotations"]["readOnlyHint"] and t["title"] for t in tools))
        found = json.loads(out[2]["result"]["content"][0]["text"])
        self.assertEqual(found["count"], 3)
        self.assertTrue(all(r["price_usd"] <= 1000 for r in found["results"]))
        self.assertTrue(out[3]["result"]["isError"])
        self.assertEqual(out[4]["error"]["code"], -32602)
        self.assertEqual(out[5]["error"]["code"], -32601)

    def test_bad_json_gets_parse_error(self):
        p = subprocess.run([sys.executable, "-B", str(ROOT / "mcp_server.py")], input="{oops\n", capture_output=True, text=True, timeout=20)
        self.assertEqual(json.loads(p.stdout)["error"]["code"], -32700)


class BuildTests(unittest.TestCase):
    def test_built_files_match_data(self):
        subprocess.run([sys.executable, "-B", str(ROOT / "build.py")], check=True, capture_output=True)
        data = json.loads((ROOT / "docs" / "products.json").read_text())
        self.assertEqual(len(data["products"]), len(directory.public_products()))
        html = (ROOT / "docs" / "index.html").read_text()
        self.assertIn("Prices checked 2026-12-12", html)
        self.assertNotIn("__", html.replace("__proto__", ""))


if __name__ == "__main__":
    unittest.main(verbosity=2)
