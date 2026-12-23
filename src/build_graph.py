#!/usr/bin/env python3
"""
Module 3: Supply Chain Provenance Network Builder (供应链网络)

Builds a typed directed graph with:
  - Nodes: model, dataset, author, license
  - Edges: trained_on, finetuned_from, quantized_from, merged_from,
           distilled_from, converted_from, derived_from, licensed_under, created_by

Provides:
  - Direct training datasets query
  - Upstream base-model chain traversal (BFS/DFS with cycle guard)
  - Downstream derived-model query
  - 1-hop / 2-hop ego-subgraph extraction
  - Graph topological statistics (nodes, edges, components, max lineage depth, top hubs)
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any


class SupplyChainGraph:
    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: list[dict[str, Any]] = []
        self.out_adj: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.in_adj: dict[str, list[dict[str, Any]]] = defaultdict(list)

    def add_node(self, node_id: str, node_type: str, **attrs: Any) -> None:
        if node_id not in self.nodes:
            self.nodes[node_id] = {"id": node_id, "type": node_type, **attrs}
        else:
            self.nodes[node_id].update(attrs)

    def add_edge(self, source: str, target: str, relation: str, **attrs: Any) -> None:
        edge = {"source": source, "target": target, "relation": relation, **attrs}
        self.edges.append(edge)
        self.out_adj[source].append(edge)
        self.in_adj[target].append(edge)

    def get_direct_datasets(self, model_id: str) -> list[dict[str, Any]]:
        key = f"model:{model_id}"
        return [e for e in self.out_adj.get(key, []) if e["relation"] == "trained_on"]

    def get_upstream_base_models(self, model_id: str, max_depth: int = 6) -> list[dict[str, Any]]:
        """BFS upstream along model->model derivation edges."""
        start = f"model:{model_id}"
        visited = {start}
        queue = deque([(start, [start])])
        upstream: list[dict[str, Any]] = []
        model_rels = {
            "finetuned_from", "quantized_from", "merged_from",
            "distilled_from", "converted_from", "derived_from",
        }
        while queue:
            cur, path = queue.popleft()
            depth = len(path) - 1
            if depth >= max_depth:
                continue
            for e in self.out_adj.get(cur, []):
                if e["relation"] in model_rels:
                    nxt = e["target"]
                    if nxt in visited:
                        continue
                    visited.add(nxt)
                    queue.append((nxt, path + [nxt]))
                    upstream.append({
                        "path": [node.removeprefix("model:") for node in path + [nxt]],
                        "confidence": e.get("confidence", "high"),
                        "evidence_text": e.get("evidence_text", ""),
                        "parent_node": nxt,
                        "parent_id": nxt.replace("model:", "", 1),
                        "relation": e["relation"],
                        "hop": depth + 1,
                        "evidence_url": e.get("evidence_url", ""),
                    })
        return upstream

    def get_downstream_models(self, model_id: str) -> list[dict[str, Any]]:
        key = f"model:{model_id}"
        model_rels = {
            "finetuned_from", "quantized_from", "merged_from",
            "distilled_from", "converted_from", "derived_from",
        }
        return [
            {
                "child_id": e["source"].replace("model:", "", 1),
                "relation": e["relation"],
            }
            for e in self.in_adj.get(key, [])
            if e["relation"] in model_rels
        ]

    def get_ego_subgraph(self, center_node_id: str, hops: int = 2) -> dict[str, Any]:
        """Extract 1-hop or 2-hop neighborhood around a node (model/dataset) excluding noisy author hubs."""
        if center_node_id not in self.nodes:
            return {"nodes": [], "edges": []}
        allowed_rels = {
            "trained_on", "dataset_reference", "evaluated_on", "finetuned_from", "quantized_from", "merged_from",
            "distilled_from", "converted_from", "derived_from", "licensed_under",
        }
        visited = {center_node_id}
        queue = deque([(center_node_id, 0)])
        sub_edges: list[dict[str, Any]] = []
        seen_e: set[tuple[str, str, str]] = set()
        while queue:
            cur, d = queue.popleft()
            if d >= hops:
                continue
            for e in self.out_adj.get(cur, []) + self.in_adj.get(cur, []):
                if e["relation"] not in allowed_rels:
                    continue
                other = e["target"] if e["source"] == cur else e["source"]
                ek = (e["source"], e["target"], e["relation"])
                if ek not in seen_e:
                    seen_e.add(ek)
                    sub_edges.append(e)
                # Do not expand further through license nodes to avoid hairball
                if other not in visited:
                    visited.add(other)
                    if not other.startswith("license:"):
                        queue.append((other, d + 1))
        return {
            "nodes": [self.nodes[nid] for nid in sorted(visited) if nid in self.nodes],
            "edges": sub_edges,
        }

    def compute_stats(self) -> dict[str, Any]:
        node_type_counts: dict[str, int] = defaultdict(int)
        for n in self.nodes.values():
            node_type_counts[n["type"]] += 1

        edge_type_counts: dict[str, int] = defaultdict(int)
        for e in self.edges:
            edge_type_counts[e["relation"]] += 1

        # Compute max derivation chain depth across model nodes
        max_depth = 0
        deepest_chain: list[str] = []
        model_rels = {
            "finetuned_from", "quantized_from", "merged_from",
            "distilled_from", "converted_from", "derived_from",
        }
        for nid, nd in self.nodes.items():
            if nd["type"] != "model":
                continue
            # DFS longest path from nid
            stack: list[tuple[str, list[str]]] = [(nid, [nid.replace("model:", "", 1)])]
            while stack:
                cur, path = stack.pop()
                if len(path) - 1 > max_depth:
                    max_depth = len(path) - 1
                    deepest_chain = path
                if len(path) >= 7:
                    continue
                for e in self.out_adj.get(cur, []):
                    if e["relation"] in model_rels:
                        nxt = e["target"]
                        nxt_label = nxt.replace("model:", "", 1)
                        if nxt_label not in path:
                            stack.append((nxt, path + [nxt_label]))

        # Top hub datasets & base models
        ds_in = sorted(
            (
                (nid.replace("dataset:", "", 1), sum(1 for e in self.in_adj.get(nid, []) if e["relation"] == "trained_on"))
                for nid, nd in self.nodes.items() if nd["type"] == "dataset"
            ),
            key=lambda x: -x[1],
        )
        bm_in = sorted(
            (
                (nid.replace("model:", "", 1), sum(1 for e in self.in_adj.get(nid, []) if e["relation"] in model_rels))
                for nid, nd in self.nodes.items() if nd["type"] == "model"
            ),
            key=lambda x: -x[1],
        )

        # Weakly connected components among model+dataset subgraph
        md_nodes = {nid for nid, nd in self.nodes.items() if nd["type"] in ("model", "dataset")}
        md_adj: dict[str, set[str]] = defaultdict(set)
        for e in self.edges:
            if e["source"] in md_nodes and e["target"] in md_nodes:
                md_adj[e["source"]].add(e["target"])
                md_adj[e["target"]].add(e["source"])
        visited: set[str] = set()
        comp_sizes: list[int] = []
        for nid in md_nodes:
            if nid in visited:
                continue
            q = deque([nid])
            visited.add(nid)
            sz = 0
            while q:
                c = q.popleft()
                sz += 1
                for nb in md_adj[c]:
                    if nb not in visited:
                        visited.add(nb)
                        q.append(nb)
            comp_sizes.append(sz)

        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_type_counts": dict(node_type_counts),
            "edge_type_counts": dict(edge_type_counts),
            "max_derivation_depth": max_depth,
            "deepest_chain": deepest_chain,
            "connected_components_md": len(comp_sizes),
            "largest_component_size": max(comp_sizes) if comp_sizes else 0,
            "top_hub_datasets": [{"id": k, "downstream_models": v} for k, v in ds_in[:8] if v > 0],
            "top_hub_base_models": [{"id": k, "derived_models": v} for k, v in bm_in[:8] if v > 0],
        }


def build_supply_chain_graph(
    models: list[dict[str, Any]],
    datasets: list[dict[str, Any]],
    ds_edges: list[dict[str, str]],
    mm_edges: list[dict[str, str]],
    model_lic_map: dict[str, dict[str, Any]],
    dataset_lic_map: dict[str, dict[str, Any]],
) -> SupplyChainGraph:
    g = SupplyChainGraph()

    for m in models:
        mid = m["id"]
        lic_rec = model_lic_map.get(mid, {})
        lic = lic_rec.get("canonical_license", "Unspecified")
        author = m.get("author") or (mid.split("/")[0] if "/" in mid else "unknown")
        g.add_node(
            f"model:{mid}",
            "model",
            label=mid,
            author=author,
            downloads=m.get("downloads") or 0,
            likes=m.get("likes") or 0,
            pipeline_tag=m.get("pipeline_tag") or "",
            license=lic,
            commercial_use=lic_rec.get("profile", {}).get("commercial_use", "未声明"),
        )
        g.add_node(f"author:{author}", "author", label=author)
        g.add_edge(f"model:{mid}", f"author:{author}", "created_by")
        g.add_node(f"license:{lic}", "license", label=lic, **lic_rec.get("profile", {}))
        g.add_edge(f"model:{mid}", f"license:{lic}", "licensed_under")

    for d in datasets:
        did = d["id"]
        lic_rec = dataset_lic_map.get(did, {})
        lic = lic_rec.get("canonical_license", "Unspecified")
        author = d.get("author") or (did.split("/")[0] if "/" in did else "community")
        g.add_node(
            f"dataset:{did}",
            "dataset",
            label=did,
            author=author,
            downloads=d.get("downloads") or 0,
            likes=d.get("likes") or 0,
            license=lic,
            commercial_use=lic_rec.get("profile", {}).get("commercial_use", "未声明"),
        )
        g.add_node(f"author:{author}", "author", label=author)
        g.add_edge(f"dataset:{did}", f"author:{author}", "created_by")
        g.add_node(f"license:{lic}", "license", label=lic, **lic_rec.get("profile", {}))
        g.add_edge(f"dataset:{did}", f"license:{lic}", "licensed_under")

    for e in ds_edges:
        mkey = f"model:{e['model_id']}"
        dkey = f"dataset:{e['dataset_id']}"
        if mkey not in g.nodes:
            g.add_node(mkey, "model", label=e["model_id"], license="Unspecified", external_stub=True)
        if dkey not in g.nodes:
            g.add_node(dkey, "dataset", label=e["dataset_id"], license="Unspecified", external_stub=True)
        g.add_edge(mkey, dkey, e.get("relation_type", "trained_on"), source_field=e.get("source", ""),
                   evidence_url=e.get("evidence_url", ""), evidence_text=e.get("evidence_text", ""),
                   confidence=e.get("confidence", "high"))

    for e in mm_edges:
        ckey = f"model:{e['child_model_id']}"
        pkey = f"model:{e['parent_model_id']}"
        if ckey not in g.nodes:
            g.add_node(ckey, "model", label=e["child_model_id"], license="Unspecified", external_stub=True)
        if pkey not in g.nodes:
            g.add_node(pkey, "model", label=e["parent_model_id"], license="Unspecified", external_stub=True)
        g.add_edge(ckey, pkey, e.get("relation_type", "derived_from"), source_field=e.get("source", ""),
                   evidence_url=e.get("evidence_url", ""), evidence_text=e.get("evidence_text", ""),
                   confidence=e.get("confidence", "high"))

    return g
