#!/usr/bin/env python3
"""
Module 5B: Lightweight REST API & Static Web Server (zero external dependencies)

Endpoints (matching Opening PPT Module 5 design):
  - GET /api/summary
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

from build_graph import build_supply_chain_graph

ANALYSIS_DIR = ROOT / "data" / "analysis"
RAW_SNAPSHOT = ROOT / "data" / "raw" / "snapshot.json"
WEB_DIR = ROOT / "web"


def load_state() -> dict[str, Any]:
    summary = json.loads((ANALYSIS_DIR / "summary.json").read_text(encoding="utf-8"))
    profiles = json.loads((ANALYSIS_DIR / "license_profiles.json").read_text(encoding="utf-8"))
    reports = json.loads((ANALYSIS_DIR / "compatibility_reports.json").read_text(encoding="utf-8"))
    snap = json.loads(RAW_SNAPSHOT.read_text(encoding="utf-8"))
    graph = build_supply_chain_graph(
        snap["models"], snap["datasets"],
        snap["model_dataset_edges"], snap["model_model_edges"],
        profiles["models"], profiles["datasets"],
    )
    return {
        "summary": summary,
        "profiles": profiles,
        "reports_map": {r["model_id"]: r for r in reports},
        "reports": reports,
        "models_map": {m["id"]: m for m in snap["models"]},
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

        if parsed.path == "/api/summary":
            return self._send_json(self.state["summary"])

        if parsed.path == "/api/search":
            q = (qs.get("q") or [""])[0].lower().strip()
            lic = (qs.get("license") or [""])[0].strip()
            level = (qs.get("level") or [""])[0].strip()
            comm = (qs.get("commercial") or [""])[0].strip()
            results = []
            for r in self.state["reports"]:
                mid = r["model_id"]
                if q and q not in mid.lower():
                    continue
                if lic and r["canonical_license"] != lic:
                    continue
                if level and r["compatibility_level"] != level:
                    continue
                if comm and r["commercial_use"] != comm:
                    continue
                results.append(r)
            return self._send_json({"count": len(results), "results": results[:100]})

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
            })

        if parsed.path == "/api/license-conflicts":
            level = (qs.get("level") or ["Conflict"])[0].strip()
            items = [r for r in self.state["reports"] if r["compatibility_level"] == level]
            return self._send_json({"level": level, "count": len(items), "items": items})

        if parsed.path == "/api/network":
            node_id = (qs.get("node_id") or [""])[0].strip()
            hops = min(max(int((qs.get("hops") or ["2"])[0]), 1), 2)
            g = self.state["graph"]
            if node_id:
                return self._send_json(g.get_ego_subgraph(node_id, hops=hops))
            return self._send_json({"stats": g.compute_stats()})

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
