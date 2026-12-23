#!/usr/bin/env python3
"""
Module 5B: Lightweight REST API & Static Web Server (zero external dependencies)

Endpoints (matching Opening PPT Module 5 design):
  - GET /api/catalog, /api/datasets, /api/summary
  - GET /api/search?q=<keyword>&license=<lic>&level=<compat>&commercial=<comm>
  - GET /api/provenance?model_id=<id>
  - GET /api/license-conflicts?level=<Conflict|Needs Legal Review|...>
  - GET /api/network?node_id=<model:id>&hops=<1|2>
  - GET /  -> serves web/index.html interactive prototype
"""

from __future__ import annotations

import json
import sys
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build_graph import SupplyChainGraph

ANALYSIS_DIR = ROOT / "data" / "analysis"
WEB_DIR = ROOT / "web"


def load_state() -> dict[str, Any]:
    summary = json.loads((ANALYSIS_DIR / "summary.json").read_text(encoding="utf-8"))
    profiles = json.loads((ANALYSIS_DIR / "license_profiles.json").read_text(encoding="utf-8"))
    reports = json.loads((ANALYSIS_DIR / "compatibility_reports.json").read_text(encoding="utf-8"))
    data = json.loads((ANALYSIS_DIR / "supply_chain_graph.json").read_text(encoding="utf-8"))
    graph = SupplyChainGraph()
    graph.nodes = {n["id"]: n for n in data["nodes"]}
    for edge in data["edges"]:
        graph.add_edge(**edge)
    bundle = (WEB_DIR / "app_data.js").read_text(encoding="utf-8")
    catalog = json.loads(bundle.removeprefix("window.HF_ANALYSIS_DATA = ").strip().removesuffix(";"))
    if catalog["summary"] != summary:
        raise ValueError("快照与前端数据版本不一致，请执行 python src/run_analysis.py")
    return {
        "summary": summary,
        "profiles": profiles,
        "reports_map": {r["model_id"]: r for r in reports},
        "reports": reports,
        "catalog": catalog,
        "datasets_map": {d["id"]: d for d in catalog["datasets"]},
        "graph": graph,
    }


class APIHandler(SimpleHTTPRequestHandler):
    state: dict[str, Any] = {}

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/api/catalog":
            return self._send_json(self.state["catalog"])

        if parsed.path == "/api/summary":
            return self._send_json(self.state["summary"])

        if parsed.path in ("/api/search", "/api/datasets"):
            kind = "datasets" if parsed.path == "/api/datasets" else "models"
            def param(name, default=""):
                return qs.get(name, [default])[0].strip()
            if kind == "datasets" and param("dataset_id"):
                item = self.state["datasets_map"].get(param("dataset_id"))
                return self._send_json(item or {"error": "unknown dataset"}, 200 if item else 404)
            try:
                limit, offset, minimum = int(param("limit", "100")), int(param("offset", "0")), int(param("min_downloads", "0"))
                if not 1 <= limit <= 500 or min(offset, minimum) < 0:
                    raise ValueError
            except ValueError:
                return self._send_json({"error": "invalid limit, offset or min_downloads"}, 400)
            results = []
            for item in self.state["catalog"][kind]:
                name = " ".join([item["id"], item["author"], item["task"]]).lower()
                if param("q").lower() not in name or item["downloads"] < minimum:
                    continue
                fields = {"license": item["license"], "level": item.get("compatibility_level"),
                          "commercial": item["profile"]["commercial_use"], "author": item["author"], "task": item["task"]}
                if any(param(k) and param(k) != v for k, v in fields.items()):
                    continue
                results.append(self.state["reports_map"][item["id"]] if kind == "models" else item)
            return self._send_json({"count": len(results), "results": results[offset:offset+limit]})

        if parsed.path == "/api/provenance":
            mid = (qs.get("model_id") or [""])[0].strip()
            if not mid or mid not in self.state["reports_map"]:
                return self._send_json({"error": f"model_id not found: {mid}"}, status=404)
            g = self.state["graph"]
            return self._send_json({
                "model_id": mid,
                "license": self.state["profiles"]["models"][mid],
                "compatibility": self.state["reports_map"][mid],
                "upstream_models": g.get_upstream_base_models(mid),
                "downstream_models": g.get_downstream_models(mid),
                "direct_datasets": g.get_direct_datasets(mid),
                "dataset_references": [e for e in g.out_adj.get(f"model:{mid}", [])
                                       if e["target"].startswith("dataset:")],
            })

        if parsed.path == "/api/license-conflicts":
            level = (qs.get("level") or ["Conflict"])[0].strip()
            items = [r for r in self.state["reports"] if r["compatibility_level"] == level]
            return self._send_json({"level": level, "count": len(items), "items": items})

        if parsed.path == "/api/network":
            node_id = (qs.get("node_id") or [""])[0].strip()
            if qs.get("hops", ["2"])[0] not in {"1", "2"}:
                return self._send_json({"error": "hops must be 1 or 2"}, 400)
            hops = int(qs.get("hops", ["2"])[0])
            g = self.state["graph"]
            if node_id and node_id not in g.nodes:
                return self._send_json({"error": "unknown node"}, 404)
            if node_id:
                return self._send_json(g.get_ego_subgraph(node_id, hops=hops))
            return self._send_json({"stats": g.compute_stats()})

        if parsed.path.startswith("/api/"):
            return self._send_json({"error": "unknown endpoint"}, 404)
        return super().do_GET()


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    APIHandler.state = load_state()
    server = ThreadingHTTPServer(("127.0.0.1", port), APIHandler)
    print(f"Serving HF License Analysis Web & API at http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
