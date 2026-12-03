/* Four views of three backend gate values: the browser never promotes a real review to pass. */
const genderDialog = document.getElementById("genderDialog");
let lastGateResult = null;

/* 兼容「简化写法」的门控结果（name / reference / summary / next_action 代码）。
   真实后端用 test_name / reference_range / answer；这里只补齐缺失字段，绝不改门控值。 */
const ACTION_TEXT = {
  review_by_doctor: "建议由医生复核后继续",
  consult_doctor: "请咨询医生",
  supplement_info: "请补充报告信息后重试",
};

function normalizePayload(result) {
  if (!result || typeof result !== "object") return result;
  const view = { ...result };
  const items = view.lab_results || view.items || [];
  view.answer = view.answer || view.summary || "";
  view.lab_results = items.map((item) => ({
    ...item,
    test_name: item.test_name || item.indicator_name || item.name || item.abbreviation || "指标",
    abbreviation: item.abbreviation || item.indicator || "",
    reference_range: item.reference_range || item.reference || "未提供",
    status: item.status || "unknown",
  }));
  if (typeof view.next_action === "string" && ACTION_TEXT[view.next_action]) {
    view.next_action = ACTION_TEXT[view.next_action];
  }
  view.conflicts = (view.conflicts || []).map((conflict) => (
    typeof conflict === "string" ? { field: "复核说明", detail: conflict } : conflict
  ));
  if (!view.evidence_status) {
    // 只有 pass / abstain 能由门控值推出证据状态；review 的证据状态未知，保持"待复核"。
    if (view.decision_gate === "pass") view.evidence_status = "found";
    else if (view.decision_gate === "abstain") view.evidence_status = "missing";
  }
  return view;
}

function setGateBusy(busy) {
  window.MEDTRACE_FLOW?.busy(busy);
  document.querySelector(".output-card").setAttribute("aria-busy", String(busy));
  document.querySelectorAll("[data-gate-demo], .sample-button, .asset-button, .quick-action, #removeFile, #clearInput").forEach((button) => { button.disabled = busy; });
  document.querySelectorAll("#analyzeForm input, #analyzeForm textarea, #analyzeForm select, #imageServiceForm input, #imageServiceForm button").forEach((input) => { input.disabled = busy; });
}

function openGenderDialog() {
  document.getElementById("clarificationGender").value = genderInput.value;
  if (!genderDialog.open) genderDialog.showModal();
  document.getElementById("clarificationGender").focus();
}

function renderResult(result) {
  result = normalizePayload(result);
  // Render raw readings neutrally until the server permits a definitive interpretation.
  const gate = ["pass", "review", "abstain"].includes(result.decision_gate) ? result.decision_gate : "review";
  const view = { ...result, decision_gate: gate };
  if (gate !== "pass") {
    view.lab_results = (result.lab_results || result.items || []).map((item) => ({ ...item, status: "unknown" }));
    view.reasoning = [];
    view.answer = gate === "review" ? (result.review_summary ? "以下为人工核对后提交的读数，部分证据条件仍待确认，暂不作异常方向判定。" : "以下为本次报告的原始读数，暂不作异常方向判定。请先完成上方复核。") : "";
  }
  renderReportDetails(view);
  const environment = document.getElementById("environmentLabel");
  if (environment) environment.textContent = result.transport === "nexent-image-http"
    ? "图片解读 · 请核对原图" : "演示环境 · 合成数据";
  lastGateResult = result;
  window.MEDTRACE_REVIEW?.render(result);
  resultPanel.dataset.gate = gate;
  document.querySelector("[data-gate-content]").hidden = gate === "abstain";
  const passOnly = { ".reasoning-block": result.reasoning?.length, "#openGraph": result.graph?.nodes?.length,
    ".retrieval-block": result.retrieval?.sources?.length, ".evidence-block": result.knowledge_evidence?.raw_json };
  Object.entries(passOnly).forEach(([selector, available]) => { document.querySelector(selector).hidden = gate !== "pass" || !available; });
  const missingInfo = gate === "review" && result.evidence_status === "missing_info";
  const missingGender = gate === "review" && missingInfo && (result.clarification?.field === "gender" || !result.clarification?.field);
  const conflict = gate === "review" && result.evidence_status === "conflict";
  document.getElementById("decisionGate").className = `decision-gate ${gate}`;
  document.getElementById("gateSymbol").textContent = ({ pass: "✓", review: "!", abstain: "×" })[gate];
  document.getElementById("gateTitle").textContent = gate === "pass" ? "门控判定：通过" : gate === "abstain" ? "知识库未收录，无法提供解读" : missingInfo || missingGender ? "缺少关键信息" : "门控判定：需人工复核";
  const labels = { found: "证据已找到", consistent: "证据一致", conflict: "证据冲突", missing_info: "信息待补充", low_confidence: "数值待核对", missing: "依据不足" };
  document.getElementById("gateBadge").textContent = labels[result.evidence_status] || "待复核";
  document.getElementById("gateAction").textContent = gate === "abstain" ? (result.next_action || "当前没有可用检验依据，请咨询专业人员。") : conflict ? "来源参考区间不一致，请人工确认适用依据后再继续。" : (result.next_action || "请核对报告与来源依据。");
  if (result.review_message) document.getElementById("gateAction").textContent = result.review_message;
  document.getElementById("clarificationBox").classList.toggle("hidden", !missingGender);
  document.getElementById("clarificationPrompt").textContent = "该指标区分男女，请补充性别后重新解读。";
  document.getElementById("confidenceAlert").classList.toggle("hidden", result.evidence_status !== "low_confidence");
  if (result.evidence_status === "low_confidence") {
    const confidence = result.metadata?.extraction_confidence;
    document.getElementById("confidenceAlert").textContent = confidence != null && Number.isFinite(Number(confidence))
      ? `${result.metadata?.confidence_kind === "uncalibrated-ocr-score" ? "OCR 读字评分" : "提取置信度"} ${Math.round(Number(confidence) * 100)}%，请人工核对原始数值与单位。`
      : "提取结果存在未确认字段，请人工核对原始数值与单位。";
  }
  document.getElementById("disclaimer").textContent = result.disclaimer || "本结果仅供辅助参考，不构成任何临床诊断或用药建议。医学决策请务必以执业医师意见为准。";
  document.querySelectorAll(".status-chip.unknown").forEach((tag) => { tag.textContent = "待复核"; });
  const container = document.getElementById("gateConflicts");
  container.replaceChildren();
  // 有冲突条目就渲染：真实 payload 只在 conflict 时带，简化写法可能只是文字说明。
  if ((result.conflicts || []).length) (result.conflicts || []).forEach((item) => renderConflict(item, result, container));
  document.getElementById("auditPanel").open = false;
  document.getElementById("auditMode").textContent = result.transport === "nexent-image-http" ? "图片接口判定记录" : window.MEDTRACE_CONFIG.mode === "demo" || result.request_id?.startsWith("mock-") ? "演示判定记录" : "接口判定记录";
  // Do not flash a stale sex prompt after the user corrected it.
  window.MEDTRACE_FLOW?.result();
  if (missingGender && !result.metadata?.human_verified) openGenderDialog();
}

function renderConflict(conflict, result, container) {
  // 文本型冲突（如简化写法里的字符串）没有两版来源，按提示卡渲染，不硬凑对比列。
  if (!conflict.source_a && !conflict.source_b && !conflict.range_a && !conflict.range_b) {
    const simple = document.createElement("article");
    simple.className = "conflict-comparison";
    const simpleTitle = document.createElement("h4");
    simpleTitle.textContent = conflict.field || "复核说明";
    const simpleNote = document.createElement("p");
    simpleNote.className = "conflict-note";
    simpleNote.textContent = conflict.detail || "";
    simple.append(simpleTitle, simpleNote);
    container.append(simple);
    return;
  }
  const card = document.createElement("article");
  card.className = "conflict-comparison";
  const title = document.createElement("h4");
  title.textContent = conflict.synthetic ? "合成数据 · 参考区间差异" : "参考区间差异";
  const columns = document.createElement("div");
  columns.className = "conflict-columns";
  // Real gate payloads carry the verdict per source (position_a/b) but not the range text,
  // so a missing range falls back to the recorded position instead of a dead placeholder.
  const positionLabels = { above: "高于该来源上限", within: "在该来源区间内", below: "低于该来源下限" };
  const dimensionLabels = { male: "男", female: "女" };
  const dimension = dimensionLabels[conflict.dimension] || "";
  ["a", "b"].forEach((side, index) => {
    const sourceId = conflict[`source_${side}`] || conflict.sources?.[index] || `来源 ${side.toUpperCase()}`;
    const citation = (result.citations || []).find((entry) => entry.source_id === sourceId);
    const panel = document.createElement("div");
    panel.className = "conflict-source";
    const source = document.createElement("span");
    source.textContent = `来源 ${side.toUpperCase()} · ${sourceId}`;
    const rangeText = conflict[`range_${side}`] || citation?.range_display || citation?.reference_range;
    const position = conflict[`position_${side}`];
    const range = document.createElement("strong");
    range.textContent = rangeText || positionLabels[position] || "区间见差异详情";
    const version = document.createElement("small");
    version.textContent = citation?.version
      ? `版本 ${citation.version}`
      : conflict.synthetic
        ? "演示规则，非正式医学标准"
        : `${dimension ? `适用范围：${dimension}` : "来源版本"} · 见下方差异详情`;
    panel.append(source, range, version);
    columns.append(panel);
  });
  const note = document.createElement("p");
  note.className = "conflict-note";
  note.textContent = conflict.detail || "两个来源给出的区间不同，当前停止确定性解读。";
  card.append(title, columns, note);
  container.append(card);
}

document.querySelectorAll("[data-gate-demo]").forEach((button) => {
  button.addEventListener("click", () => {
    if (submitButton.disabled) return;
    document.querySelectorAll("[data-gate-demo]").forEach((other) => other.setAttribute("aria-pressed", String(other === button)));
    loadSample(button.dataset.gateDemo);
    form.requestSubmit();
  });
});
document.getElementById("applyGender").addEventListener("click", () => {
  if (lastGateResult?.metadata?.human_verified && window.MEDTRACE_REVIEW) window.MEDTRACE_REVIEW.completeInfo();
  else openGenderDialog();
});
document.querySelectorAll("[data-patient-sex]").forEach(button=>button.addEventListener("click",()=>{
  if(submitButton.disabled)return;
  genderInput.value=button.dataset.patientSex;
  genderDialog.close();form.requestSubmit();
}));
document.getElementById("genderDialogForm").addEventListener("submit", (event) => {
  event.preventDefault();
  const value = document.getElementById("clarificationGender").value;
  if (!value || submitButton.disabled) return;
  genderInput.value = value;
  genderDialog.close();
  form.requestSubmit();
});
["closeGenderDialog", "deferGender"].forEach((id) => document.getElementById(id).addEventListener("click", () => genderDialog.close()));
// Opening a reference must also open the collapsed source list.
document.getElementById("answerCitations").addEventListener("click", (event) => {
  if (event.target.closest("a")) document.querySelector(".sources-block").open = true;
});
// An edited input no longer describes the previous result.
[rawTextInput, medicationsInput, genderInput].forEach((input) => input.addEventListener("input", () => {
  if (!lastGateResult) return;
  window.MEDTRACE_FLOW?.input({ scroll: false });
  resultPanel.classList.add("hidden");
  emptyState.classList.remove("hidden");
  emptyState.querySelector("strong").textContent = "输入已更新";
  emptyState.querySelector("span").textContent = "点击生成，按本次输入重新核对。";
}));
