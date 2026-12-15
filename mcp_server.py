#!/usr/bin/env python3
"""A local MCP server (stdio) for the ball machine directory. Read-only, no network, no keys.

Run:  python3 mcp_server.py
Client config:  {"command": "python3", "args": ["/path/to/mcp_server.py"]}
"""
import json
import sys

import directory

SUPPORTED = ["2025-06-18", "2025-03-26", "2024-11-05"]
SPORTS = ["tennis", "pickleball", "padel"]
TOOLS = [
    {
        "name": "search_ball_machines",
        "title": "Search ball machines",
        "description": ("Search a directory of tennis and pickleball ball machines and robots by budget, sport, type, brand "
                        "and features. Results are ordered by price and include the price, the date it was checked, and a link "
                        "to the seller. Some links earn the directory's publisher a commission; those results say so in a "
                        "'disclosure' field, which should be shown to the user."),
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string", "description": "Optional words, e.g. a brand or model name."},
            "max_price_usd": {"type": "number", "description": "Maximum price in US dollars."},
            "sport": {"type": "string", "enum": SPORTS},
            "type": {"type": "string", "enum": list(directory.TYPES), "description": "; ".join("%s = %s" % kv for kv in directory.TYPES.items())},
            "brand": {"type": "string"},
            "tracks_player": {"type": "boolean"},
            "moves": {"type": "boolean", "description": "True for machines that drive around the court."},
            "limit": {"type": "integer", "minimum": 1, "maximum": 30, "default": 10}}},
        "annotations": {"title": "Search ball machines", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
    {
        "name": "get_ball_machine",
        "title": "Get one ball machine",
        "description": "Get the full record of one ball machine by its id, as returned by search_ball_machines.",
        "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]},
        "annotations": {"title": "Get one ball machine", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
    {
        "name": "get_directory_info",
        "title": "About this directory",
        "description": "Describe what the directory covers, when prices were last checked, how results are ordered, and the commission disclosure.",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"title": "About this directory", "readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
    },
]
INSTRUCTIONS = ("Read-only directory of tennis and pickleball ball machines. Prices are a snapshot with a check date; tell the user "
                "to confirm the price at the seller. If a result has a 'disclosure' field, tell the user before they follow the link.")


def result_text(obj):
    return {"content": [{"type": "text", "text": json.dumps(obj, ensure_ascii=False)}], "structuredContent": obj if isinstance(obj, dict) else {"results": obj}}


def call_tool(name, args):
    rows = directory.public_products()
    if name == "search_ball_machines":
        hits = directory.search(rows, **{k: args.get(k) for k in ("query", "max_price_usd", "sport", "type", "brand", "tracks_player", "moves", "limit") if k in args})
        return result_text({"count": len(hits), "results": hits})
    if name == "get_ball_machine":
        hit = [r for r in rows if r["id"] == args.get("id")]
        if not hit:
            return {"isError": True, "content": [{"type": "text", "text": "No ball machine with id %r." % args.get("id")}]}
        return result_text(hit[0])
    if name == "get_directory_info":
        _, brands, meta, _ = directory.load()
        info = {k: meta[k] for k in ("title", "category", "price_checked", "price_note", "ordering")}
        info.update(brands=[b["name"] for b in brands.values()], machines=len(rows), disclosure=directory.DISCLOSURE,
                    any_commission_links=any(r["is_affiliate_link"] for r in rows))
        return result_text(info)
    raise KeyError(name)


def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if mid is None:                       # notification: no reply
        return None
    if method == "initialize":
        asked = (msg.get("params") or {}).get("protocolVersion")
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": asked if asked in SUPPORTED else SUPPORTED[0],
            "capabilities": {"tools": {}}, "serverInfo": {"name": "ball-machine-directory", "version": "0.1.0"}, "instructions": INSTRUCTIONS}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params") or {}
        try:
            return {"jsonrpc": "2.0", "id": mid, "result": call_tool(params.get("name"), params.get("arguments") or {})}
        except KeyError:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": "Unknown tool: %s" % params.get("name")}}
        except (TypeError, ValueError) as e:
            return {"jsonrpc": "2.0", "id": mid, "result": {"isError": True, "content": [{"type": "text", "text": "Bad arguments: %s" % e}]}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "Method not found: %s" % method}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            reply = handle(json.loads(line))
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
