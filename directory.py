"""Shared logic for the ball machine directory: load data, attach affiliate links, search."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DISCLOSURE = ("The publisher of this directory earns a commission if you buy through this link or code, "
              "at no extra cost to you. Commissions do not change the order or the descriptions.")
TYPES = {
    "feeder": "Feeds balls; no player tracking",
    "tracking_feeder": "Feeds balls and tracks the player; stays in place",
    "self_moving": "Drives around the court while feeding",
    "rally_robot": "Moves and returns your shots",
}

TYPE_LABELS = {"feeder": "Feeder", "tracking_feeder": "Feeder that tracks you", "self_moving": "Self-moving", "rally_robot": "Rally robot"}


def _read(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def load():
    products = _read("products.json")
    brands = {b["id"]: b for b in _read("brands.json")}
    meta = _read("meta.json")
    affiliates = {k: v for k, v in _read("affiliates.json").items() if not k.startswith("_")}
    return products, brands, meta, affiliates


def buy_link(product, affiliates):
    """The link to use for a product, and whether it is a commission link."""
    aff = affiliates.get(product["brand"])
    if not aff:
        return product["url"], False, None
    template = aff.get("link_template", "")
    link = template.replace("{url}", product["url"])
    if not link.startswith("https://"):
        raise ValueError("affiliate link for %s must start with https://" % product["brand"])
    return link, True, aff.get("code")


def public_products():
    """Products as published: brand name, price date and the link to use."""
    products, brands, meta, affiliates = load()
    out = []
    for p in products:
        link, is_aff, code = buy_link(p, affiliates)
        row = dict(p)
        row["brand_name"] = brands[p["brand"]]["name"]
        row["type_description"] = TYPES[p["type"]]
        row["price_checked"] = p.get("price_checked", meta["price_checked"])
        row["price_source"] = p.get("price_source", "official store")
        row["buy_url"] = link
        row["is_affiliate_link"] = is_aff
        if is_aff:
            row["coupon_code"] = code
            row["disclosure"] = DISCLOSURE
        out.append(row)
    return out


def search(rows, query="", max_price_usd=None, sport=None, type=None, brand=None,
           tracks_player=None, moves=None, limit=10):
    """Filter by the given fields, then order by price. Commission plays no part."""
    tokens = [t for t in re.findall(r"[a-z0-9]+", (query or "").lower()) if t not in {"a", "the", "and", "for", "ball", "machine", "machines"}]
    hits = []
    for r in rows:
        if max_price_usd is not None and r["price_usd"] > max_price_usd:
            continue
        if sport and sport not in r["sports"]:
            continue
        if type and r["type"] != type:
            continue
        if brand and brand.lower() not in (r["brand"], r["brand_name"].lower()):
            continue
        if tracks_player is not None and r["tracks_player"] != tracks_player:
            continue
        if moves is not None and r["moves"] != moves:
            continue
        hay = " ".join([r["name"], r["brand_name"], r.get("note", ""), r["type_description"], " ".join(r["sports"])]).lower()
        if tokens and not all(t in hay for t in tokens):
            continue
        hits.append(r)
    hits.sort(key=lambda r: (r["price_usd"], r["name"]))
    return hits[: max(1, min(int(limit or 10), 30))]
