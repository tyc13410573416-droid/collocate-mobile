/* Knowledge-base version update / rollback demo (from 阶段三 rollback_demo).
   Talks to /api/version/* when a phase-3 backend is served; otherwise runs the same
   contract against clearly-labelled in-memory demo data so the UI can still be shown.
   It never touches the gate state or the report result rendered by app.js/gate-ui.js. */
(() => {
  const $ = (id) => document.getElementById(id);
  const modal = $("versionModal");
  if (!modal) return;

  const ui = {
    status: $("versionStatus"),
    indicator: $("vdIndicator"),
    value: $("vdValue"),
    gender: $("vdGender"),
    error: $("vdError"),
    state: $("vdState"),
    audit: $("vdAudit"),
    eval: $("vdEvalResult"),
    impact: $("vdImpactResult"),
  };

  let catalog = null;
  let mode = null; // "api" | "mock"
  let busy = false;
  let lastFocused = null;

  const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[ch]));

  const GENDER_LABEL = { male: "男", female: "女", "": "未知" };
  const statusLabel = { high: "高于上限", low: "低于下限", normal: "区间内" };
  // 后端返回 within / above / below，前端统一显示成中文。
  const STATUS_TEXT = { within: "区间内", above: "高于上限", below: "低于下限", normal: "区间内", high: "高于上限", low: "低于下限" };
  const statusText = (value) => STATUS_TEXT[value] || value || "—";

  /* ---------------- demo data (same shape as /api/version/*) ---------------- */

  const DEFAULT_INDICATORS = [
    {
      indicator: "alt", name: "丙氨酸氨基转移酶", active: "WS/T 404.1-2012", unit: "U/L",
      versions: [
        { source_id: "WS/T 404.1-2012", version: "v1", effective_date: "2012", low: 9, high: 50, note: "男 9–50 U/L" },
        { source_id: "WS/T 404.1-2023修订", version: "v2", effective_date: "2023", low: 9, high: 40, note: "男 9–40 U/L（模拟修订）" },
      ],
    },
    {
      indicator: "cr", name: "血肌酐", active: "WS/T 404.5-2012", unit: "μmol/L",
      versions: [
        { source_id: "WS/T 404.5-2012", version: "v1", effective_date: "2012", low: 57, high: 97, note: "男 57–97 μmol/L" },
        { source_id: "WS/T 404.5-2023修订", version: "v2", effective_date: "2023", low: 59, high: 104, note: "男 59–104 μmol/L（模拟修订）" },
      ],
    },
    {
      indicator: "wbc", name: "白细胞计数", active: "WS/T 405-2012", unit: "×10^9/L",
      versions: [
        { source_id: "WS/T 405-2012", version: "v1", effective_date: "2012", low: 3.5, high: 9.5, note: "成人 3.5–9.5 ×10^9/L" },
        { source_id: "WS/T 405-2023修订", version: "v2", effective_date: "2023", low: 4.0, high: 10.0, note: "成人 4.0–10.0 ×10^9/L（模拟修订）" },
      ],
    },
  ];

  const clone = (value) => JSON.parse(JSON.stringify(value));
  const mock = {
    indicators: clone(DEFAULT_INDICATORS),
    audit: [],
    find(indicator) { return this.indicators.find((entry) => entry.indicator === indicator); },
    version(entry, sourceId) { return entry.versions.find((v) => v.source_id === sourceId) || null; },
    activeVersion(entry) { return this.version(entry, entry.active) || entry.versions[0]; },
    rate(entry, value, version) {
      if (!Number.isFinite(value)) return "normal";
      if (value > version.high) return "high";
      if (value < version.low) return "low";
      return "normal";
    },
    log(action, indicator, sourceId) {
      this.audit.push({ at: new Date().toISOString(), action, indicator, source_id: sourceId, operator: "web-ui" });
    },
    list() { return { indicators: this.indicators.map((ea) => ({ indicator: ea.indicator, name: ea.name, active: ea.active, versions: ea.versions })) }; },
    state() {
      return { active: Object.fromEntries(this.indicators.map((ea) => [ea.indicator, ea.active])), audit_log: this.audit };
    },
    evaluate({ indicator, value, gender }) {
      const entry = this.find(indicator);
      const version = this.activeVersion(entry);
      const status = this.rate(entry, Number(value), version);
      const side = status === "high" ? "偏高侧" : status === "low" ? "偏低侧" : "区间内";
      return {
        decision_gate: "pass",
        evidence_status: "found",
        confidence: 0.95,
        next_action: status === "normal"
          ? `该检测值位于参考区间内（${version.note}）`
          : `该检测值${status === "high" ? "高于参考上限" : "低于参考下限"}，方向为${GENDER_LABEL[gender] || "未知"}中的${side}`,
        source_versions: [{ effective_date: version.effective_date, source_id: version.source_id, version: version.version }],
        status,
      };
    },
    propose({ indicator, source_id }) {
      const entry = this.find(indicator);
      const before = this.activeVersion(entry);
      const after = this.version(entry, source_id) || entry.versions.find((v) => v.source_id !== entry.active) || before;
      const probes = Array.from(new Set([before.low - 1, before.low, before.high, before.high + 1, after.low, after.high])).sort((a, b) => a - b);
      const rows = probes.map((value) => ({
        label: `${value} ${entry.unit}`,
        status_before: statusLabel[this.rate(entry, value, before)],
        status_after: statusLabel[this.rate(entry, value, after)],
        changed: this.rate(entry, value, before) !== this.rate(entry, value, after),
      }));
      return {
        candidate: { source_id: after.source_id, note: after.note },
        affected: rows.filter((row) => row.changed),
        unaffected: rows.filter((row) => !row.changed),
      };
    },
    apply({ indicator, source_id }) {
      const entry = this.find(indicator);
      const target = this.version(entry, source_id) || entry.versions.find((v) => v.source_id !== entry.active);
      if (!target) throw new Error("候选版本不存在");
      entry.active = target.source_id;
      this.log("apply_version", indicator, target.source_id);
      return { ok: true };
    },
    rollback({ indicator }) {
      const entry = this.find(indicator);
      const target = entry.versions.find((v) => v.source_id !== entry.active) || entry.versions[0];
      entry.active = target.source_id;
      this.log("rollback_version", indicator, target.source_id);
      return { ok: true };
    },
    reset() {
      this.indicators = clone(DEFAULT_INDICATORS);
      this.audit = [];
      return { ok: true };
    },
  };

  /* ---------------- transport ---------------- */

  // The rollback service may live on a separate backend (the team tunnel, for example).
  // Reuse the address configured in 「关于本演示」 when one is present.
  const apiBase = () => String(window.MEDTRACE_CONFIG?.imageApiBase || "").replace(/\/+$/, "");
  const endpoint = (path) => `${apiBase()}${path}`;

  async function request(path, body) {
    if (mode === "mock") return mockCall(path, body);
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000);
    try {
      const res = await fetch(endpoint(path), {
        method: body ? "POST" : "GET",
        signal: controller.signal,
        headers: body ? { "Content-Type": "application/json" } : {},
        body: body ? JSON.stringify(body) : undefined,
      });
      let data = null;
      try { data = await res.json(); } catch { data = null; }
      if (!res.ok || !data) throw new Error((data && data.error) || `HTTP ${res.status}`);
      return data;
    } finally {
      clearTimeout(timer);
    }
  }

  function mockCall(path, body) {
    const action = path.split("/").pop();
    if (action === "list") return mock.list();
    if (action === "state") return mock.state();
    if (action === "evaluate") return mock.evaluate(body || {});
    if (action === "propose") return mock.propose(body || {});
    if (action === "apply") return mock.apply(body || {});
    if (action === "rollback") return mock.rollback(body || {});
    if (action === "reset") return mock.reset();
    throw new Error(`未知接口 ${path}`);
  }

  function setStatus(kind, text) {
    ui.status.className = `version-status ${kind ? `is-${kind}` : ""}`;
    ui.status.textContent = text || "";
  }

  function setError(message) { ui.error.textContent = message || ""; }

  function setBusy(value) {
    busy = value;
    ["vdEval", "vdImpact", "vdApply", "vdRollback", "vdReset"].forEach((id) => {
      const button = $(id);
      if (button) button.disabled = value;
    });
  }

  /* ---------------- rendering ---------------- */

  function renderOptions() {
    ui.indicator.innerHTML = catalog.map((entry) =>
      `<option value="${esc(entry.indicator)}">${esc(entry.name)}（${esc(entry.indicator)}）</option>`).join("");
  }

  async function refreshState() {
    const state = await request("/api/version/state");
    const active = state.active || {};
    ui.state.innerHTML = catalog.length
      ? catalog.map((entry) => {
        const version = (entry.versions || []).find((item) => item.source_id === active[entry.indicator]);
        return `<div class="version-kv">${esc(entry.name)}（${esc(entry.indicator)}）当前版本：<span class="version-id">${esc(version ? version.source_id : "—")}</span></div>`;
      }).join("")
      : '<div class="version-dim">暂无指标</div>';
    const log = state.audit_log || [];
    ui.audit.textContent = log.length
      ? log.slice(-8).reverse().map((entry) => `[${entry.at}] ${entry.action} ${entry.indicator} -> ${entry.source_id}（${entry.operator}）`).join("\n")
      : "暂无记录";
  }

  function renderEval(result) {
    if (!result) { ui.eval.innerHTML = '<div class="version-dim">尚未评估</div>'; return; }
    const gate = ["pass", "review", "abstain"].includes(result.decision_gate) ? result.decision_gate : "review";
    const versions = (result.source_versions || []).map((item) => {
      if (typeof item === "string") return item;
      const tag = item.version || item.source_version;
      return `${item.source_id || ""}${tag ? `（${tag}${item.effective_date ? ` · ${item.effective_date}` : ""}）` : ""}`;
    }).join("，");
    ui.eval.innerHTML =
      `<span class="version-badge ${gate}">${esc(gate)}</span> <span class="version-dim">/ ${esc(result.evidence_status)} · confidence=${esc(result.confidence)}</span>` +
      `<div class="version-kv">${esc(result.next_action)}</div>` +
      `<div class="version-kv version-dim">source_versions：${esc(versions || "—")}</div>`;
  }

  function renderImpact(impact) {
    const rows = [...(impact.affected || []), ...(impact.unaffected || [])].map((sample) =>
      `<tr><td>${esc(sample.label)}</td><td>${esc(statusText(sample.status_before))}</td><td>${esc(statusText(sample.status_after))}</td>` +
      `<td class="${sample.changed ? "changed-yes" : "changed-no"}">${sample.changed ? "是" : "否"}</td></tr>`).join("");
    const candidate = impact.candidate || {};
    ui.impact.innerHTML =
      `<div class="version-note">候选版本：${esc(candidate.source_id || "—")} · ${esc(candidate.note || "")}</div>` +
      `<table class="version-table"><tr><th>样本</th><th>更新前</th><th>更新后</th><th>结论改变</th></tr>${rows}</table>` +
      `<div class="version-kv version-dim">受影响样本 ${(impact.affected || []).length} 条，需人工确认后生效。</div>`;
  }

  /* ---------------- actions ---------------- */

  async function guard(task) {
    if (busy) return;
    setBusy(true);
    setError("");
    try { await task(); }
    catch (error) {
      const message = error && error.name === "AbortError" ? "版本服务响应超时" : (error.message || "请求失败");
      setError(message);
    } finally { setBusy(false); }
  }

  async function doEval() {
    const result = await request("/api/version/evaluate", {
      indicator: ui.indicator.value,
      value: Number(ui.value.value),
      gender: ui.gender.value,
    });
    renderEval(result);
    await refreshState();
  }

  async function doImpact() {
    const indicator = ui.indicator.value;
    const entry = catalog.find((item) => item.indicator === indicator);
    const candidate = ((entry && entry.versions) || []).find((version) => version.source_id !== (entry && entry.active)) || {};
    const impact = await request("/api/version/propose", { indicator, source_id: candidate.source_id });
    renderImpact(impact);
  }

  async function applyOrRollback(kind) {
    const indicator = ui.indicator.value;
    const entry = catalog.find((item) => item.indicator === indicator);
    if (kind === "apply") {
      const candidate = ((entry && entry.versions) || []).find((version) => version.source_id !== (entry && entry.active)) || {};
      await request("/api/version/apply", { indicator, source_id: candidate.source_id, operator: "web-ui" });
    } else {
      await request("/api/version/rollback", { indicator, operator: "web-ui" });
    }
    await reloadCatalog();
    await doEval();
  }

  async function reloadCatalog() {
    const data = await request("/api/version/list");
    catalog = data.indicators || [];
    renderOptions();
    await refreshState();
  }

  /* ---------------- lifecycle ---------------- */

  async function open() {
    lastFocused = document.activeElement;
    modal.classList.remove("hidden");
    document.body.style.overflow = "hidden";
    // Focus the dialog itself so the close button does not show a focus ring on touch.
    modal.querySelector(".version-dialog")?.focus({ preventScroll: true });
    if (catalog) return;
    setError("");
    setStatus("", "");
    try {
      const data = await request("/api/version/list");
      mode = "api";
      catalog = data.indicators || [];
      setStatus("live", apiBase()
        ? `已接通版本服务（${apiBase()}），以下为真实判定。`
        : "已接通阶段三版本服务（/api/version/*），以下为真实判定。");
    } catch (error) {
      mode = "mock";
      catalog = mock.list().indicators;
      const reason = error && error.name === "AbortError" ? "响应超时" : (error.message || "接口不可用");
      setStatus("mock", apiBase()
        ? `已配置后端但版本接口不可用（${reason}），当前展示本机演示数据，结构与真实接口一致；仅用于演示流程，不代表真实标准修订。`
        : "未接通版本服务（/api/version/*），当前展示本机演示数据，结构与真实接口一致；仅用于演示流程，不代表真实标准修订。");
    }
    renderOptions();
    await guard(async () => { await refreshState(); await doEval(); });
  }

  function close() {
    modal.classList.add("hidden");
    document.body.style.overflow = "";
    if (lastFocused && typeof lastFocused.focus === "function") lastFocused.focus({ preventScroll: true });
  }

  document.querySelectorAll("[data-open-version]").forEach((button) => {
    button.addEventListener("click", () => { open(); });
  });
  $("closeVersion")?.addEventListener("click", close);
  modal.addEventListener("click", (event) => { if (event.target === modal) close(); });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !modal.classList.contains("hidden")) close();
  });

  $("vdEval")?.addEventListener("click", () => guard(doEval));
  $("vdImpact")?.addEventListener("click", () => guard(doImpact));
  $("vdApply")?.addEventListener("click", () => guard(() => applyOrRollback("apply")));
  $("vdRollback")?.addEventListener("click", () => guard(() => applyOrRollback("rollback")));
  $("vdReset")?.addEventListener("click", () => guard(async () => {
    await request("/api/version/reset", {});
    ui.impact.innerHTML = "";
    await reloadCatalog();
    await doEval();
  }));
  ui.indicator?.addEventListener("change", () => { ui.impact.innerHTML = ""; guard(doEval); });
  ui.value?.addEventListener("change", () => guard(doEval));
  ui.gender?.addEventListener("change", () => guard(doEval));

  // 固定入口：访问 /rollback（或 ?version=1、#rollback）时，页面加载后自动打开版本面板。
  const entry = /(^|\/)rollback\/?$/i.test(location.pathname)
    || new URLSearchParams(location.search).get("version") === "1"
    || location.hash === "#rollback";
  if (entry) open();
})();
