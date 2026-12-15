#!/usr/bin/env python3
"""Build the static site in docs/ from data/: index.html, products.json, robots.txt, llms.txt."""
import json
from html import escape
from pathlib import Path

import directory

DOCS = directory.ROOT / "docs"

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__: __COUNT__ machines compared by price</title>
<meta name="description" content="__DESC__">
<style>
:root{--ink:#17181c;--mute:#5d6470;--line:#e3e5ea;--bg:#fafaf7;--acc:#2c5bf0;--chip:#eef1fb}
*{box-sizing:border-box}body{margin:0;font:16px/1.5 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}
main{max-width:1040px;margin:0 auto;padding:28px 18px 60px}h1{font-size:30px;line-height:1.15;margin:0 0 6px}
.sub{color:var(--mute);margin:0 0 18px}.disc{border-left:4px solid var(--acc);background:var(--chip);padding:10px 14px;margin:0 0 18px;font-size:15px}
.bar{display:flex;flex-wrap:wrap;gap:10px;align-items:end;margin:0 0 14px}.bar label{font-size:13px;color:var(--mute);display:flex;flex-direction:column;gap:3px;flex:1 1 150px;max-width:230px;min-width:0}
select,input{font:inherit;padding:7px 9px;border:1px solid var(--line);border-radius:8px;background:#fff;width:100%;min-width:0}
.count{margin-left:auto;color:var(--mute);font-size:14px}
table{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{padding:11px 12px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top;font-size:15px}th{font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--mute);background:#f4f5f8}
tr:last-child td{border-bottom:0}.p{font-weight:700;white-space:nowrap}.fine{color:var(--mute);font-size:13px}
.tag{display:inline-block;background:var(--chip);border-radius:999px;padding:1px 9px;font-size:12px;margin:0 4px 3px 0;color:#2a3a7a}
a.btn{display:inline-block;background:var(--acc);color:#fff;text-decoration:none;padding:7px 12px;border-radius:8px;font-size:14px;white-space:nowrap}
.wrap{overflow-x:auto}.code{font-size:13px;margin-top:4px}footer{margin-top:26px;color:var(--mute);font-size:14px}
@media(max-width:640px){h1{font-size:25px}.bar label{max-width:none}thead{display:none}table,tbody,tr,td{display:block;width:100%}tr{padding:12px;border-bottom:1px solid var(--line)}td{border:0;padding:3px 0}.count{margin-left:0;width:100%}}
</style></head><body><main>
<h1>__TITLE__</h1>
<p class="sub">__CATEGORY__. __COUNT__ machines from __BRANDS__ brands. Prices checked __CHECKED__. __ORDERING__</p>
__DISCBOX__
<div class="bar">
<label>Sport<select id="sport"><option value="">Any</option><option>tennis</option><option>pickleball</option><option>padel</option></select></label>
<label>Type<select id="type"><option value="">Any</option>__TYPEOPTS__</select></label>
<label>Brand<select id="brand"><option value="">Any</option>__BRANDOPTS__</select></label>
<label>Max price (USD)<input id="max" type="number" min="0" step="50" placeholder="e.g. 1500"></label>
<span class="count" id="count"></span></div>
<div class="wrap"><table><thead><tr><th>Machine</th><th>Type</th><th>Sports</th><th>Price</th><th>Seller</th></tr></thead><tbody id="rows"></tbody></table></div>
<footer><p>__PRICENOTE__ Corrections and listings: <a href="mailto:__EMAIL__">__EMAIL__</a>. For agents: the same data is in <a href="products.json">products.json</a>, and a local MCP server is in the repository.</p></footer>
</main>
<script>
const DATA = __DATA__;
const money = n => "$" + n.toLocaleString("en-US");
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function render(){
  const f = id => document.getElementById(id).value;
  const max = parseFloat(f("max"));
  const rows = DATA.products.filter(p => (!f("sport") || p.sports.includes(f("sport"))) && (!f("type") || p.type === f("type")) &&
    (!f("brand") || p.brand === f("brand")) && (isNaN(max) || p.price_usd <= max)).sort((a,b) => a.price_usd - b.price_usd || a.name.localeCompare(b.name));
  document.getElementById("count").textContent = rows.length + " of " + DATA.products.length + " machines";
  document.getElementById("rows").innerHTML = rows.map(p => {
    const sale = p.list_price_usd ? ' <span class="fine">list ' + money(p.list_price_usd) + '</span>' : "";
    const code = p.coupon_code ? '<div class="code">Code: <b>' + esc(p.coupon_code) + '</b></div>' : "";
    const aff = p.is_affiliate_link ? '<div class="fine">Commission link</div>' : "";
    return '<tr><td><b>' + esc(p.name) + '</b><div class="fine">' + esc(p.note || "") + '</div></td>' +
      '<td>' + esc(p.type_description) + '</td><td>' + p.sports.map(s => '<span class="tag">' + s + '</span>').join("") + '</td>' +
      '<td class="p">' + money(p.price_usd) + sale + '<div class="fine">' + esc(p.price_source) + ', ' + esc(p.price_checked) + '</div></td>' +
      '<td><a class="btn" rel="sponsored noopener" href="' + esc(p.buy_url) + '">' + esc(p.brand_name) + ' store</a>' + aff + code + '</td></tr>';
  }).join("") || '<tr><td colspan="5">No machine matches these filters.</td></tr>';
}
["sport","type","brand","max"].forEach(id => document.getElementById(id).addEventListener("input", render));
render();
</script>
<script type="application/ld+json">__LD__</script>
</body></html>
"""


def main():
    rows = directory.public_products()
    _, brands, meta, _ = directory.load()
    any_aff = any(r["is_affiliate_link"] for r in rows)
    DOCS.mkdir(exist_ok=True)
    payload = {"title": meta["title"], "price_checked": meta["price_checked"], "price_note": meta["price_note"], "ordering": meta["ordering"],
               "disclosure": directory.DISCLOSURE if any_aff else None, "products": rows}
    (DOCS / "products.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": r["name"], "brand": {"@type": "Brand", "name": r["brand_name"]},
         "offers": {"@type": "Offer", "price": r["price_usd"], "priceCurrency": "USD", "url": r["url"]}}}
        for i, r in enumerate(sorted(rows, key=lambda r: r["price_usd"]))]}
    page = PAGE
    for key, val in {
        "__TITLE__": escape(meta["title"]), "__COUNT__": str(len(rows)), "__BRANDS__": str(len(brands)), "__CHECKED__": escape(meta["price_checked"]),
        "__CATEGORY__": escape(meta["category"].capitalize()), "__ORDERING__": escape(meta["ordering"]), "__PRICENOTE__": escape(meta["price_note"]), "__EMAIL__": escape(meta.get("contact_email", "")),
        "__DESC__": escape("Compare %d %s by price, type and sport. Prices checked %s." % (len(rows), meta["category"], meta["price_checked"])),
        "__DISCBOX__": '<div class="disc"><b>Commission disclosure.</b> %s</div>' % escape(directory.DISCLOSURE) if any_aff else "",
        "__TYPEOPTS__": "".join('<option value="%s">%s</option>' % (k, escape(v)) for k, v in directory.TYPE_LABELS.items()),
        "__BRANDOPTS__": "".join('<option value="%s">%s</option>' % (k, escape(b["name"])) for k, b in brands.items()),
        "__DATA__": json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"),
        "__LD__": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
    }.items():
        page = page.replace(key, val)
    (DOCS / "index.html").write_text(page, encoding="utf-8")
    base = meta.get("site_url", "").rstrip("/")
    (DOCS / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: Claude-SearchBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /\n"
        + ("\nSitemap: %s/sitemap.xml\n" % base if base else ""), encoding="utf-8")
    if base:
        (DOCS / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>%s/</loc><lastmod>%s</lastmod></url></urlset>\n' % (base, meta["price_checked"]), encoding="utf-8")
    (DOCS / "llms.txt").write_text(
        "# %s\n\n> %s. %d machines; prices checked %s. %s\n\n- [Directory page](%s/): filterable table\n- [products.json](%s/products.json): the same data for programs\n"
        % (meta["title"], meta["category"].capitalize(), len(rows), meta["price_checked"], meta["ordering"], base, base), encoding="utf-8")
    print("built: %d products, %d brands, commission links: %d" % (len(rows), len(brands), sum(r["is_affiliate_link"] for r in rows)))


if __name__ == "__main__":
    main()
