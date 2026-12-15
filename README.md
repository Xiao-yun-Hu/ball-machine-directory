# Ball Machine Directory

A small, read-only directory of tennis and pickleball ball machines: price, type, sports, a check date, and a link to the seller. Humans get a filterable page; programs get `docs/products.json` or a local MCP server.

- Page: `docs/index.html` (static; works from GitHub Pages)
- Data for programs: `docs/products.json`
- Local MCP server (stdio, no network, no keys): `python3 mcp_server.py`
  Client config: `{"command": "python3", "args": ["/path/to/mcp_server.py"]}`
  Tools: `search_ball_machines`, `get_ball_machine`, `get_directory_info`

## How it works
Edit `data/*.json`, run `python3 build.py`, run `python3 tests/test_all.py`.

- `data/products.json`: one row per machine. Add a row, keep `url` to the seller's own page.
- `data/meta.json`: the date prices were checked, the ordering statement, and `site_url` once the page has an address.
- `data/affiliates.json`: add a brand once its affiliate program has approved us. `link_template` is the program's link with `{url}` where the product page address goes; `code` is the coupon code. The page then shows the link, the code, a "Commission link" label and the disclosure.

## Rules the code enforces
- Results are ordered by price. Commission plays no part (tested).
- A commission link always carries a disclosure, on the page and in the MCP/JSON output.
- Affiliate links must be HTTPS.

## What is not here
Prices are a dated snapshot, not live. Stock is not tracked. Product descriptions are our own short notes, not copied from sellers.
