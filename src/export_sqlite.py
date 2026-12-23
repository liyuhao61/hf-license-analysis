"""Build a disposable, queryable local index from the analysis results."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile

OUT = Path(__file__).resolve().parents[1] / "data/analysis"

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE nodes(id TEXT PRIMARY KEY, kind TEXT NOT NULL, name TEXT, external INTEGER,
                   license TEXT, commercial_use TEXT, downloads INTEGER, level TEXT);
CREATE TABLE edges(source TEXT REFERENCES nodes(id), target TEXT REFERENCES nodes(id),
                   relation TEXT NOT NULL, confidence TEXT, evidence_url TEXT, evidence_text TEXT,
                   PRIMARY KEY(source,target,relation));
CREATE INDEX reverse_edges ON edges(target,relation);
CREATE TABLE declarations(node TEXT PRIMARY KEY REFERENCES nodes(id), primary_source TEXT, discrepancy TEXT,
                          card_url TEXT, license_url TEXT, details TEXT);
CREATE TABLE findings(model TEXT REFERENCES nodes(id), rule TEXT, level TEXT, severity TEXT,
                      upstream TEXT, explanation TEXT, evidence_urls TEXT);
CREATE INDEX findings_by_model ON findings(model,rule);
CREATE TABLE snapshot(collected_at TEXT, summary TEXT);
CREATE VIEW training AS
  SELECT e.source AS model, e.target AS dataset, m.license AS model_license, d.license AS dataset_license,
         d.external, e.confidence, e.evidence_url
  FROM edges e JOIN nodes m ON e.source=m.id JOIN nodes d ON e.target=d.id
  WHERE e.relation='trained_on';
"""


def export_database(path=OUT / "analysis.sqlite3"):
    def read(name):
        return json.loads((OUT / (name+".json")).read_text(encoding="utf-8"))
    def encode(item):
        return json.dumps(item, ensure_ascii=False)
    graph = read("supply_chain_graph")
    summary = read("summary")
    profiles = read("license_profiles")
    reports = read("compatibility_reports")
    with NamedTemporaryFile(dir=path.parent, suffix=".sqlite3", delete=False) as handle:
        temp = Path(handle.name)
    try:
        with closing(sqlite3.connect(temp)) as conn, conn:
            conn.executescript(SCHEMA)
            conn.execute("INSERT INTO snapshot VALUES (?,?)", (summary["collected_at"], encode(summary)))
            conn.executemany("INSERT INTO nodes VALUES (?,?,?,?,?,?,?,?)", (
                (n["id"], n["type"], n.get("label"), int(n.get("external_stub", False)), n.get("license"),
                 n.get("commercial_use"), n.get("downloads"), n.get("compatibility_level")) for n in graph["nodes"]))
            conn.executemany("INSERT INTO edges VALUES (?,?,?,?,?,?)", (
                (e["source"], e["target"], e["relation"], e.get("confidence"), e.get("evidence_url"),
                 e.get("evidence_text")) for e in graph["edges"]))
            conn.executemany("INSERT INTO declarations VALUES (?,?,?,?,?,?)", (
                (kind+":"+mid, r["primary_source"], r["discrepancy_type"], r["card_url"],
                 r["license_file_url"], encode(r)) for kind in ("model", "dataset")
                for mid,r in profiles[kind+"s"].items()))
            conn.executemany("INSERT INTO findings VALUES (?,?,?,?,?,?,?)", (
                ("model:"+r["model_id"], f["rule_id"], f["level"], f["severity"], f["upstream_entity"],
                 f["explanation"], encode(f["evidence_urls"])) for r in reports for f in r["findings"]))
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    export_database()
