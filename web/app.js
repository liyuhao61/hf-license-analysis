"use strict";
const byId = id => document.getElementById(id);
const levels = {
  "Conflict": ["潜在冲突", "risk"],
  "Needs Legal Review": ["需复核", "check"],
  "Insufficient Information": ["信息不足", ""],
  "Likely Compatible": ["可能兼容", "good"],
  "Compatible": ["兼容", "good"]
};
const relations = {
  trained_on: "训练数据", evaluated_on: "评测数据", dataset_reference: "用途待核实",
  finetuned_from: "微调", quantized_from: "量化", distilled_from: "蒸馏",
  derived_from: "衍生", converted_from: "转换", merged_from: "合并"
};
const dimensions = {
  commercial_use: "商用范围", attribution: "署名要求", share_alike: "相同方式共享",
  derivative_restrictions: "衍生限制", field_restrictions: "用途限制"
};
const sourceNames = {
  hf_tag: "平台标签", yaml_license_name: "卡片许可名称", yaml_front_matter: "卡片元数据",
  readme_text: "卡片正文", license_file: "许可文件", hf_tag_other: "自定义声明", none: "缺少声明"
};
const offline = location.protocol === "file:";
let catalog, active, filtered, findings, reviewRows, focusKey, paths;
let kind = "model", page = 0, rpage = 0, gpage = 0, differences = false, graphRequest = 0;
const entities = new Map(), graphHistory = [];
const escapeMap = {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"};
const esc = value => String(value ?? "").replace(/[&<>"']/g, c => escapeMap[c]);
const badge = level => `<span class="badge ${levels[level]?.[1] || ""}">${esc(levels[level]?.[0] || level)}</span>`;
const external = (url, label) => /^https:\/\/huggingface\.co\//.test(url)
  ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(label)} ↗</a>` : "";
const link = (key, label = key.slice(key.indexOf(":") + 1)) => entities.has(key)
  ? `<button class="link" data-key="${esc(key)}">${esc(label)}</button>`
  : `${esc(label)} <span class="muted">未收录</span>`;

function options(id, placeholder, values) {
  const select = byId(id);
  select.replaceChildren(new Option(placeholder, ""));
  for (const [key, label] of values) select.add(new Option(label, key));
}
function setFields() {
  const list = catalog[kind + "s"];
  for (const [key, name] of [["license", "全部许可证"], ["task","全部任务"], ["author","全部作者"]]) {
    const values = [...new Set(list.map(m => m[key]).filter(Boolean))].sort();
    options(key, name, values.map(v => [v, v]));
  }
  const models = kind === "model";
  byId("level").hidden = !models;
  byId("entityLabel").textContent = models ? "模型" : "数据集";
  byId("resultLabel").textContent = models ? "兼容等级" : "引用模型";
  document.querySelectorAll("[data-kind]").forEach(b => b.ariaPressed = String(b.dataset.kind === kind));
}
function resetFilters() {
  for (const key of ["search", "level", "task", "author", "license", "commercial", "minimum"]) byId(key).value = "";
  filterRows();
}
function filterRows() {
  const query = byId("search").value.trim().toLowerCase();
  const match = (id, value) => !byId(id).value || byId(id).value === value;
  filtered = catalog[kind + "s"].filter(r =>
    [r.id, r.author, r.task].join(" ").toLowerCase().includes(query)
    && match("level", r.compatibility_level) && match("license", r.license)
    && match("commercial", r.profile.commercial_use) && match("author", r.author)
    && match("task", r.task) && r.downloads >= Number(byId("minimum").value));
  page = 0;
  renderRows();
}
function paginate(prefix, index, size, total) {
  byId(prefix + "prev").disabled = index === 0;
  byId(prefix + "next").disabled = (index + 1) * size >= total;
  byId(prefix + "page").textContent = total ? `${index+1} / ${Math.ceil(total/size)}` : "没有匹配结果";
}
function renderRows() {
  const items = filtered.slice(page * 20, (page + 1) * 20);
  byId("count").textContent = `${filtered.length} 个${kind === "model" ? "模型" : "数据集"}`;
  byId("rows").innerHTML = items.map(m => `<tr data-id="${esc(m.id)}">
    <td>${link(kind + ":" + m.id)}<div class="muted">${m.downloads.toLocaleString()} 次下载</div></td>
    <td>${esc(m.license)}</td><td>${kind === "model" ? badge(m.compatibility_level) : m.consumers.length}</td></tr>`).join("");
  byId("rows").parentElement.parentElement.scrollTop = 0;
  paginate("", page, 20, filtered.length);
  renderDetail(items[0]);
}
function renderFinding(f) {
  return `<div class="finding">${badge(f.level)}　<strong>${esc(f.rule_id.split("_")[0])}　${esc(f.rule_name)}</strong>
    <p>${esc(f.explanation)}</p>${f.path?.length > 1 ? `<p class="muted">${esc(f.path.join(" → "))}</p>` : ""}
    ${f.evidence_text ? `<blockquote>${esc(f.evidence_text)}</blockquote>` : ""}
    ${f.evidence_urls.map((url, i) => external(url, "证据 " + (i+1))).join("　")}</div>`;
}
function renderDetail(m) {
  active = m;
  const container = byId("detail");
  container.scrollTop = 0;
  if (!m) {
    container.textContent = "没有匹配的记录，请更改筛选条件。";
    return;
  }
  document.querySelectorAll("#rows tr").forEach(row => row.classList.toggle("current", row.dataset.id === m.id));
  const e = m.evidence;
  const sources = [
    ["平台标签", e.raw_tag_licenses], ["卡片元数据", e.yaml_licenses], ["自定义许可名", [e.yaml_license_name]],
    ["正文提及", e.readme_detected_licenses], ["许可文件", e.license_file_licenses]
  ];
  const terms = m.upstream_terms;
  const constraints = terms?.count ? `<details><summary>上游条件汇总（${terms.count} 项）</summary>
    <p>按维度列出已知的最严格条件，适用范围仍需核对。有 ${terms.unresolved.length} 项来源待核实。</p>
    ${Object.entries(terms.dimensions).map(([key,item]) => `<div class="source">${dimensions[key]} · ${esc(item.value)}
      <div class="muted">${item.sources.map(id=>link(id)).join("　")}</div></div>`).join("")}</details>` : "";
  const edges = m.references || m.consumers;
  const refs = edges.map(edge => `<div class="source">${badge(relations[edge.relation])}
    ${link(kind === "model" ? edge.target : edge.source)}　${external(edge.evidence_url, "原文")}
    <p class="muted">${esc(edge.evidence_text)}</p></div>`).join("");
  const upstream = (m.upstream || []).map(u => `<div class="source">
    ${u.hop} 跳 · ${relations[u.relation]}　${link(u.parent_node)}　${external(u.evidence_url, "来源")}
    <div class="muted">${esc(u.path.join(" → "))}</div></div>`).join("");
  const children = (m.downstream || []).map(c => link("model:" + c.child_id)).join("<br>");
  container.innerHTML = `<h2>${esc(m.id)}</h2>
    ${m.compatibility_level ? badge(m.compatibility_level) : '<span class="badge data">数据集</span>'}
    ${esc(m.task || "任务未声明")}　${external(m.url, "Hub 仓库")}
    <div class="actions"><button class="primary" id="viewGraph">查看图谱</button>
    <button id="md">导出 Markdown</button><button id="json">导出 JSON</button></div>
    <h3>${esc(m.license)}　<span class="muted">依据 · ${esc(sourceNames[m.license_source || e.primary_source])}</span></h3>
    <div class="fields">${Object.entries(dimensions).map(([key,label]) =>
      `<div><span>${label}</span>${esc(m.profile[key])}</div>`).join("")}</div>
    ${constraints}
    <details><summary>许可声明与原文</summary>
      ${sources.map(([source, values]) => `<p>${source}　${esc(values.filter(Boolean).join(" / ") || "—")}</p>`).join("")}
      ${e.card_excerpt ? `<blockquote>${esc(e.card_excerpt)}</blockquote>` : ""}
      ${e.license_excerpt ? `<blockquote>${esc(e.license_excerpt)}</blockquote>` : ""}
      ${external(e.card_url, "README")}　${external(e.license_file_url, "许可文件")}</details>
    ${e.discrepancy_detail ? `<p>${esc(e.discrepancy_detail)}</p>` : ""}
    ${kind === "model" ? `<h3>规则提示（${m.findings.length}）</h3>
      ${m.findings.map(renderFinding).join("") || '<p class="muted">已有证据中未命中风险规则。</p>'}` : ""}
    <details open><summary>${kind === "model" ? "关联数据集" : "关联模型"}（${edges.length}）</summary>${refs}</details>
    ${upstream ? `<details open><summary>上游基模型（${m.upstream.length}）</summary>${upstream}</details>` : ""}
    ${children ? `<details><summary>下游模型（${m.downstream.length}）</summary>${children}</details>` : ""}`;
  byId("viewGraph").onclick = () => openGraph(kind + ":" + m.id);
  byId("md").onclick = () => download(m.id, "md", markdown(m));
  byId("json").onclick = () => download(m.id, "json", JSON.stringify(m, null, 2));
}
function download(name, type, text) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], {type:"text/plain;charset=utf-8"}));
  a.download = name.replace(/[^\w.-]/g, "_") + "." + type;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 3000);
}
function markdown(m) {
  const lines = ["# " + m.id, "", m.url, "", "样本时间 " + catalog.summary.collected_at,
    "主许可 " + m.license, "许可候选 " + m.evidence.license_candidates.join(", "),
    "证据 " + m.evidence.card_url, m.evidence.license_file_url, m.evidence.discrepancy_detail,
    ...Object.entries(dimensions).map(([key,label]) => "- " + label + "　" + m.profile[key]),
    "", "## 关联来源"];
  for (const e of m.references || m.consumers) lines.push(`- ${e.source} → ${e.target}（${relations[e.relation]}） ${e.evidence_url}`);
  for (const u of m.upstream || []) lines.push(`- ${u.path.join(" → ")}（${relations[u.relation]}） ${u.evidence_url}`);
  if (m.upstream_terms?.count) {
    lines.push("", "## 上游条件汇总", "仅列已知最严格条件，适用范围仍需核实。");
    for (const [key, term] of Object.entries(m.upstream_terms.dimensions)) {
      lines.push("- " + dimensions[key] + "　" + term.value + "　" + term.sources.join("、"));
    }
    lines.push("待核实来源　" + (m.upstream_terms.unresolved.join("、") || "无"));
  }
  if (m.findings) {
    lines.push("", "## 规则筛查结果　" + m.compatibility_level);
    for (const f of m.findings) lines.push(`- ${f.rule_id}　${f.explanation} ${f.evidence_urls.join(" ")}`);
  }
  return lines.join("\n");
}
function show(view) {
  document.querySelectorAll("main > section").forEach(el => el.hidden = el.id !== view);
  document.querySelectorAll("[data-view]").forEach(el => el.ariaPressed = String(el.dataset.view === view));
}
function selectKey(key) {
  kind = key.split(":")[0];
  setFields();
  resetFilters();
  const item = entities.get(key);
  page = Math.floor(filtered.indexOf(item) / 20);
  renderRows();
  renderDetail(item);
  show("explore");
  document.querySelector("tr.current")?.scrollIntoView({block:"nearest"});
}

function nodeButton(key, center = false) {
  const item = entities.get(key);
  const label = key.slice(key.indexOf(":") + 1);
  const note = item ? [item.license, levels[item.compatibility_level]?.[0]].filter(Boolean).join(" · ") : "外部引用";
  return `<button class="node ${levels[item?.compatibility_level]?.[1] || "unknown"}-node ${key.split(":")[0]} ${center ? "center" : ""}" data-node="${esc(key)}">
    ${esc(label)}<small>${esc(note)}</small></button>`;
}
function graphPaths(edges, hops) {
  const adjacent = new Map();
  const filter = byId("relation").value;
  for (const e of edges) {
    if (!relations[e.relation] || (filter && e.relation !== filter)) continue;
    for (const id of [e.source, e.target]) {
      if (!adjacent.has(id)) adjacent.set(id, []);
      adjacent.get(id).push(e);
    }
  }
  const result = [];
  for (const e of adjacent.get(focusKey) || []) {
    const next = e.source === focusKey ? e.target : e.source;
    const more = hops === 2 ? adjacent.get(next).filter(edge => edge !== e) : [];
    if (!more.length) result.push([e]);
    for (const second of more) result.push([e, second]);
  }
  return result;
}
function renderGraph() {
  const lines = paths.slice(gpage * 8, (gpage + 1) * 8);
  byId("graphTitle").innerHTML = link(focusKey);
  byId("graphCount").textContent = `${paths.length} 条关联路径`;
  byId("graph").innerHTML = lines.map((edges, i) => {
    let key = focusKey;
    let html = nodeButton(key, true);
    edges.forEach((edge, j) => {
      const reverse = key !== edge.source;
      key = reverse ? edge.source : edge.target;
      html += `<button class="edge ${reverse ? "reverse" : ""}" data-edge="${i + gpage*8},${j}">${relations[edge.relation]}</button>` + nodeButton(key);
    });
    return `<div class="path">${html}</div>`;
  }).join("") || "当前条件下没有可展示的依赖关系。";
  byId("edgeEvidence").replaceChildren();
  byId("back").disabled = !graphHistory.length;
  paginate("g", gpage, 8, paths.length);
}
async function openGraph(key, record = true) {
  if (focusKey && record && key !== focusKey) graphHistory.push(focusKey);
  focusKey = key;
  byId("focus").value = key;
  show("network");
  const request = ++graphRequest;
  const hops = Number(byId("hops").value);
  let edges = catalog.network.edges;
  if (!offline && !window.HF_ANALYSIS_DATA && entities.has(key)) {
    try {
      const result = await api("network", {node_id:key, hops});
      edges = result.edges;
    } catch {
      byId("status").textContent = "图谱服务不可用，已切换到快照数据";
    }
  }
  if (request !== graphRequest) return;
  paths = graphPaths(edges, hops);
  gpage = 0;
  renderGraph();
}
function review() {
  const query = byId("reviewQuery").value.trim().toLowerCase();
  const rule = byId("rule").value, level = byId("reviewLevel").value;
  const list = differences ? [...entities.values()].filter(item => item.evidence.needs_review)
    .map(item => ({key: item.evidence.entity_type + ":" + item.id, id:item.id, evidence:item.evidence})) : findings;
  reviewRows = list.filter(f => (differences || ((!rule || f.rule_id === rule) && (!level || f.level === level)))
    && [f.id, f.upstream_entity, f.explanation, f.evidence?.discrepancy_detail].join(" ").toLowerCase().includes(query));
  byId("rule").hidden = byId("reviewLevel").hidden = differences;
  byId("differences").ariaPressed = String(differences);
  byId("findingCount").textContent = `${reviewRows.length} 条${differences ? "待复核的许可声明" : "规则提示"}`;
  byId("exportList").disabled = !reviewRows.length;
  byId("findings").innerHTML = reviewRows.slice(rpage*10, (rpage+1)*10).map(f =>
    `<article>${link(f.key)}${differences ? `<p>${esc(f.evidence.discrepancy_detail)}　${esc(f.evidence.license_candidates.join(" / "))}</p>`
      : renderFinding(f)}</article>`).join("");
  paginate("r", rpage, 10, reviewRows.length);
}
function stats() {
  const s = catalog.summary, o = s.overview, c = s.coverage;
  const cards = [["模型",o.models_count],["数据集",o.datasets_count],["图谱节点",s.graph_stats.total_nodes],["有向边",s.graph_stats.total_edges]];
  const bars = (title, rows, count) => `<section class="panel"><h2>${title}</h2>${rows.map(([label,n]) =>
    `<div class="bar"><span>${esc(label)}</span><div><i style="width:${100*n/(count || 1)}%"></i></div><span>${n} · ${(100*n/(count || 1)).toFixed(1)}%</span></div>`).join("")}</section>`;
  byId("stats").innerHTML = `<div class="numbers">${cards.map(([label,n]) =>
    `<div class="panel"><b>${n.toLocaleString()}</b>${label}</div>`).join("")}</div>`
    + bars("模型筛查结果", Object.entries(levels).map(([k,[name]]) => [name,s.compatibility_level_distribution[k] || 0]),o.models_count)
    + bars("数据集用途",Object.entries(s.dataset_roles).map(([k,v]) => [relations[k],v]),o.model_dataset_edges)
    + bars("模型商用范围",Object.entries(s.model_commercial_distribution),o.models_count)
    + bars("数据集商用范围",Object.entries(s.dataset_commercial_distribution),o.datasets_count)
    + bars("模型主许可 · 前八类",Object.entries(s.model_license_distribution).slice(0,8),o.models_count)
    + bars("数据集主许可 · 前八类",Object.entries(s.dataset_license_distribution).slice(0,8),o.datasets_count)
    + `<div class="panel"><h2>来源覆盖</h2><p>${o.models_with_dataset} 个模型有训练证据，共 ${o.training_edges} 条训练关系，其中 ${c.training_edges_resolved} 条匹配到数据集元数据。</p>
      <p>模型和数据集的许可未识别率分别为 ${o.model_unspecified_rate_pct}% 和 ${o.dataset_unspecified_rate_pct}%。</p></div>
      <div class="panel"><h2>衍生模型许可变化</h2><p>排除直接基模型多于 8 个的聚合仓库，以及一端许可未知或自定义的关系后，${c.comparable_nonaggregate_pairs} 对父子模型中有 ${c.different_nonaggregate_pairs} 对主许可不同。</p>
      <p>最长观测路径　${esc(s.graph_stats.deepest_chain.join(" → "))}</p></div>`;
}
async function api(route, params = {}) {
  const response = await fetch("/api/" + route + "?" + new URLSearchParams(params));
  if (!response.ok) throw Error("HTTP " + response.status);
  return response.json();
}
async function loadCatalog() {
  if (!offline) {
    try { return await api("catalog"); } catch { /* Static HTTP servers can use the offline bundle. */ }
  }
  await new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = "app_data.js";
    script.onload = resolve;
    script.onerror = reject;
    document.head.append(script);
  });
  return window.HF_ANALYSIS_DATA;
}
async function start() {
  catalog = await loadCatalog();
  for (const type of ["model", "dataset"]) {
    for (const row of catalog[type + "s"]) entities.set(type + ":" + row.id, row);
  }
  findings = catalog.models.flatMap(m => m.findings.map(f => ({...f, id:m.id, key:"model:"+m.id})));
  findings.sort((a,b) => Object.keys(levels).indexOf(a.level) - Object.keys(levels).indexOf(b.level));
  const s = catalog.summary;
  byId("status").textContent = `${window.HF_ANALYSIS_DATA ? "本地快照" : "本地 API"}　${s.collected_at.slice(0,10)}　 /　${catalog.models.length} 模型　${catalog.datasets.length} 数据集`;
  const levelOptions = Object.entries(levels).map(([k,[v]]) => [k,v]);
  options("level", "全部等级", levelOptions);
  options("reviewLevel", "全部等级", levelOptions.slice(0,3));
  options("rule", "全部规则", [...new Map(findings.map(f => [f.rule_id, f.rule_id.split("_")[0]+" "+f.rule_name]))].sort());
  options("commercial", "商用范围", ["商用","受限商用","非商用","仅限学术","未声明"].map(v=>[v,v]));
  options("relation", "全部关系", Object.entries(relations));
  for (const key of entities.keys()) byId("entities").append(new Option(key,key));
  document.addEventListener("click", event => {
    const target = event.target.closest("button, tr[data-id]");
    if (!target) return;
    const d = target.dataset;
    if (d.view === "network") {
      const current = active && !byId("explore").hidden && kind + ":" + active.id;
      openGraph(current || focusKey || kind + ":" + catalog[kind+"s"][0].id);
    }
    else if (d.view) show(d.view);
    if (d.kind) {
      kind = d.kind;
      setFields();
      resetFilters();
    }
    if (d.id) renderDetail(entities.get(kind + ":" + d.id));
    if (d.key && target.closest("#rows")) renderDetail(entities.get(d.key));
    else if (d.key) selectKey(d.key);
    if (d.node && d.node !== focusKey) openGraph(d.node);
    if (d.edge) {
      const [i,j] = d.edge.split(",").map(Number);
      const edge = paths[i][j];
      byId("edgeEvidence").innerHTML = `<strong>${esc(edge.source)} → ${esc(edge.target)}</strong>
        <blockquote>${esc(edge.evidence_text)}</blockquote>${external(edge.evidence_url,"查看关系来源")}　置信度 ${esc(edge.confidence)}`;
    }
  });
  byId("more").onclick = () => {
    byId("advanced").hidden = !byId("advanced").hidden;
    byId("more").ariaExpanded = String(!byId("advanced").hidden);
  };
  for (const id of ["search","level","license","commercial","task","author","minimum"]) byId(id).oninput = filterRows;
  byId("reset").onclick = resetFilters;
  byId("prev").onclick = () => { page--; renderRows(); };
  byId("next").onclick = () => { page++; renderRows(); };
  byId("gprev").onclick = () => { gpage--; renderGraph(); };
  byId("gnext").onclick = () => { gpage++; renderGraph(); };
  byId("rprev").onclick = () => { rpage--; review(); };
  byId("rnext").onclick = () => { rpage++; review(); };
  byId("back").onclick = () => openGraph(graphHistory.pop(), false);
  byId("locate").onclick = () => {
    const q = byId("focus").value.trim().toLowerCase();
    const keys = [...entities.keys()];
    const key = keys.find(k => [k, k.slice(k.indexOf(":")+1)].some(v => v.toLowerCase() === q))
      || keys.find(k => q && k.toLowerCase().includes(q));
    if (key) openGraph(key);
    else byId("edgeEvidence").textContent = "未找到匹配节点，请从候选项中选择。";
  };
  byId("focus").onkeydown = e => { if (e.key === "Enter") byId("locate").click(); };
  for (const id of ["hops","relation"]) byId(id).onchange = () => openGraph(focusKey);
  for (const id of ["reviewQuery","rule","reviewLevel"]) byId(id).oninput = () => { rpage=0; review(); };
  byId("differences").onclick = () => { differences=!differences; rpage=0; review(); };
  byId("exportList").onclick = () => download("review", "json", JSON.stringify(reviewRows, null, 2));
  setFields();
  filterRows();
  stats();
  review();
  document.querySelector("main").hidden = false;
}
start().catch(error => {
  byId("status").textContent = "读取失败，请先运行 python src/run_analysis.py 并刷新页面。";
  console.error(error);
});
