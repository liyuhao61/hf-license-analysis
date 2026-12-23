"""Resolve Hub references against local, sentence-level model-card evidence."""
from __future__ import annotations

import re

HUB_LINK = re.compile(
    r"https?://huggingface\.co/(?P<dataset>datasets/)?(?P<name>[\w.-]+/[\w.-]+)", re.I
)
TRAIN = re.compile(
    r"\b(?:pre[- ]?)?train(?:ed|ing) (?:on|using|data(?:sets?)?|corpus|set)\b|"
    r"(?:used|utilized) for (?:pre[- ]?)?training|\bfine[- ]?tun(?:ed|ing) (?:on|using|data)\b|\bDPOTrainer.{0,8}on\b|用于训练|训练数据|在.{0,80}上(?:训练|微调)", re.I
)
EVAL = re.compile(r"\b(?:evaluat(?:ion|ed|ing)|benchmarked|tested|test set|validation set)\b|评测|评估|测试集", re.I)
NEGATION = re.compile(r"\b(?:not|never|without|excluding)\b.{0,50}\b(?:train|fine.tun)|未用于训练", re.I)
ROLE = {
    "finetuned_from": r"(?:fine[- ]?tun(?:e|ed|ing)|adapter)(?: version)? (?:of|from|on)|微调自",
    "quantized_from": r"quanti[sz](?:ed|ation)(?: version)? (?:of|from)|量化自",
    "distilled_from": r"distill(?:ed|ation) (?:of|from)|蒸馏自",
    "merged_from": r"merge(?:d)? (?:of|from)|合并自",
    "converted_from": r"(?:converted|conversion) (?:of|from)|转换自",
    "derived_from": r"base model\s*[:：]|based on|derived from|基于",
}
PARENT = re.compile(
    r"(?:" + "|".join(f"(?P<{name}>{pattern})" for name, pattern in ROLE.items())
    + r")\s*(?:the\s+)?(?:\[[^\]]+\]\()?[*\x60]*(?:https?://huggingface\.co/)?"
      r"(?P<id>[\w.-]+/[\w.-]+)", re.I
)


def body_lines(text):
    """Keep Markdown line numbers, headings and non-code content."""
    section = ""
    fenced = False
    lines = (text or "").splitlines()
    yaml_end = 0
    if lines and lines[0].lstrip("\ufeff").strip() == "---":
        yaml_end = next((i + 1 for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), len(lines))
    for number, line in enumerate(lines, 1):
        if number <= yaml_end:
            continue
        line = line.strip()
        if line.startswith(("\x60\x60\x60", "~~~")):
            fenced = not fenced
        if fenced or not line:
            continue
        if line.startswith("#"):
            section = line.lstrip("# ").lower()
        yield number, section, line


def card_relations(model, datasets, parents):
    mid = model["id"]
    url = f"https://huggingface.co/{mid}/blob/{model.get('sha') or 'main'}/README.md"
    names = {name.lower(): name for name in datasets}
    text = model.get("_readme_text") or ""
    link_names = {m["name"].rstrip(".") for m in HUB_LINK.finditer(text) if m["dataset"]}
    all_names = set(datasets) | link_names
    for name in sorted(all_names):
        # Resolve short forms only if the same card gives one unique full ID.
        short = name.split("/")[-1].lower()
        if "/" in name and len(short) >= 4 and sum(n.lower().endswith("/"+short) for n in all_names) == 1:
            names.setdefault(short, name)
    if "imagenet" in names:
        names["imagenet-1k"] = names["imagenet"]
    for name, entry in datasets.items():
        entry.update(relation_type="dataset_reference", confidence="low",
                     evidence_text=f"datasets: {name}")
    by_parent = {name for name, _ in parents}
    for (name, _), entry in parents.items():
        entry["evidence_text"] = f"base_model: {name}"
    base_column = None
    for number, section, line in body_lines(model.get("_readme_text")):
        evidence_url = f"{url}#L{number}"
        # Model-family tables describe many checkpoints. Match only the current row.
        if line.startswith("|"):
            cells = [cell.strip(" *\x60") for cell in line.strip("|").split("|")]
            if any(c.lower() == "base model" for c in cells):
                base_column = next(i for i, c in enumerate(cells) if c.lower() == "base model")
            if base_column is not None and len(cells) > base_column and cells[0].casefold() == mid.split("/")[-1].casefold():
                link = HUB_LINK.search(cells[base_column])
                if link and not link["dataset"]:
                    pid = link["name"]
                    if pid != mid and pid not in by_parent:
                        parents[pid, "derived_from"] = dict(child_model_id=mid, parent_model_id=pid,
                            relation_type="derived_from", source="readme_table", confidence="high",
                            evidence_url=evidence_url, evidence_text=line[:480])
                        by_parent.add(pid)
        else:
            base_column = None
        for match in PARENT.finditer(line):
            pid = match["id"].rstrip(".")
            relation = next(key for key in ROLE if match[key])
            if "huggingface.co/" not in match[0] and "`" not in match[0] and "base model" not in match[0].lower():
                continue
            if re.search(r"model card|card was written|generated and labeled|architecture", line, re.I):
                continue
            if (pid == mid or pid in by_parent or pid.split("/")[0] in {"datasets", "spaces", "github.com", "docs", "papers", "collections", "blog"}
                    or re.search(r"\b(?:not|never|can be|may be)\s*$", line[:match.start()], re.I)):
                continue
            parents[pid, relation] = dict(child_model_id=mid, parent_model_id=pid,
                relation_type=relation, source="readme_text", confidence="medium",
                evidence_url=evidence_url, evidence_text=line[max(0, match.start()-60):match.end()+60])
            by_parent.add(pid)
        # A tag alone does not distinguish training from evaluation. A dataset
        # link outside a structured tag must have a role in the surrounding text.
        linked = {m[1].rstrip(".") for m in re.finditer(
            r"https?://huggingface\.co/datasets/([\w.-]+(?:/[\w.-]+)?)", line, re.I)}
        for sentence in re.split(r"(?<=[.!?。；;])\s+|,\s+(?=(?:and\s+)?(?:evaluated|tested|trained))", line):
            train = TRAIN.search(sentence)
            test = EVAL.search(sentence)
            if NEGATION.search(sentence) or re.search(
                r"\brecommend\b|\b(?:can|could|may) be (?:fine[- ]?tuned|trained)|"
                r"how to (?:train|fine[- ]?tune)|(?:train|fine[- ]?tune)\w* on .{1,60}\b(?:but )?not\b", sentence, re.I
            ):
                continue
            if not train and not test:
                train, test = TRAIN.search(section), EVAL.search(section)
            if bool(train) == bool(test):
                continue
            relation = "trained_on" if train else "evaluated_on"
            lower = sentence.lower()
            candidates = {name for name in linked if name.lower() in lower}
            for key, name in names.items():
                if key in lower and re.search(r"(?<![\w/-])" + re.escape(key) + r"(?![\w/-])", lower):
                    candidates.add(name)
            for name in sorted(candidates):
                name = names.get(name.lower(), name)
                if datasets.get(name, {}).get("relation_type") == "trained_on":
                    continue
                position = lower.find(name.lower())
                if position < 0:
                    position = lower.find(name.rsplit("/", 1)[-1].lower())
                start = max(0, position - 170)
                if name.lower() == "imagenet" and re.search(r"\bImageNet-1k\b", sentence, re.I):
                    datasets.pop(name, None)
                    name = "imagenet-1k"
                    names["imagenet"] = names["imagenet-1k"] = name
                if name not in datasets and name in linked:
                    names.setdefault(name.lower(), name)
                datasets[name] = dict(model_id=mid, dataset_id=name, relation_type=relation,
                    source="readme_text", confidence="high" if name in linked else "medium",
                    evidence_url=evidence_url, evidence_text=f"{section[:80]} | {sentence[start:start+400]}")
    return list(datasets.values()), list(parents.values())
