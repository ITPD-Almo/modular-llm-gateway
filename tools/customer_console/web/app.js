"use strict";

const read = (selector) => document.querySelector(selector);
const state = { policies: {}, requests: [], selected: null, folder: null, folderReport: null, workflow: null, sampleRun: null, review: null, ready: false, busy: false };
const controls = [read("#run-button"), read("#compare-button"), read("#drill-button")];
const builtInChanges = new Set(["metadata", "uppercase"]);
const workflowButtons = {
  "test-policy": read("#test-candidate"),
  "activate-policy": read("#activate-candidate"),
  "rollback-policy": read("#rollback-policy"),
  "sample-policy": read("#run-support-sample"),
};

function el(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function duration(ms, digits = 1) {
  return `${Number(ms).toLocaleString(undefined, { maximumFractionDigits: digits })} ms`;
}

function status(code) {
  return el("span", String(code), code >= 400 ? "status-chip fault" : "status-chip");
}

function setButtons() {
  for (const button of controls) button.disabled = !state.ready || state.busy;
  const workflow = state.workflow;
  const select = read("#policy-candidate");
  const unavailable = !workflow || state.busy;
  select.disabled = unavailable;
  workflowButtons["test-policy"].disabled = unavailable;
  workflowButtons["sample-policy"].disabled = unavailable;
  workflowButtons["rollback-policy"].disabled = unavailable || !workflow.previous;
  workflowButtons["activate-policy"].disabled = unavailable || select.value === workflow.active
    || workflow.latest?.key !== select.value || !workflow.latest.passed;
  setFolderButtons();
}

function setFolderButtons() {
  const { folder, folderReport } = state;
  const unavailable = !folder || state.busy;
  const cases = Array.from(read("#folder-cases").children);
  const atLimit = cases.length >= (folder?.max_cases ?? 5);
  const passing = folderReport?.passed && folderReport.test_id === folder?.test_id;
  const same = passing && folderReport.candidate.digest === folder.active.digest;
  for (const [index, fields] of cases.entries()) {
    fields.disabled = unavailable;
    fields.querySelector("legend").textContent = `Test ${index + 1}`;
    fields.querySelector(".remove-case").disabled = cases.length === 1;
  }
  read("#add-order-test").disabled = unavailable || atLimit;
  read("#add-folder-test").disabled = unavailable || atLimit;
  read("#test-folder").disabled = unavailable;
  read("#review-folder-activation").disabled = unavailable || !passing || same;
  read("#review-folder-rollback").disabled = unavailable || !folder?.previous;
  let gate = "Pass the sample tests to enable activation.";
  if (same) gate = "This revision is already active. Change the files to test a new revision.";
  else if (passing) gate = "Tests passed. Review which files and rules will change.";
  else if (folderReport && !folderReport.passed) gate = "A failed test prevents activation.";
  read("#folder-gate").textContent = gate;
}

function notice(message, error = false) {
  const bar = read("#result-message");
  bar.textContent = message;
  bar.classList.toggle("error", error);
  bar.hidden = !message;
}

function updatePolicyDescription() {
  const select = read("#policy");
  const option = select.querySelector('option[value="drop-in"]');
  if (state.policies["drop-in"] && !option) {
    const item = el("option", "Folder plugins");
    item.value = "drop-in";
    select.append(item);
  } else if (!state.policies["drop-in"] && option) {
    if (select.value === "drop-in") select.value = "baseline";
    option.remove();
  }
  const policy = state.policies[select.value];
  if (policy) read("#policy-info").textContent = policy.description;
  read("#compare-button").textContent = select.value === "drop-in" ? "Compare with baseline" : "Compare both policies";
}

function pluginNotice(message, error = false) {
  const notice = read("#plugin-message");
  notice.textContent = message;
  notice.classList.toggle("error", error);
  notice.hidden = !message;
}

function renderFolder() {
  const folder = state.folder;
  read("#drop-ins").hidden = !folder;
  read("#plugin-nav").hidden = !folder;
  if (!folder) return;

  read("#plugin-path").textContent = folder.path;
  read("#folder-active").textContent = folder.active.name;
  read("#folder-active-digest").textContent = `Config ${folder.active.digest}`;
  read("#folder-previous").textContent = folder.previous?.name ?? "None yet";
  read("#folder-previous-digest").textContent = folder.previous ? `Config ${folder.previous.digest}` : "";
  const list = read("#plugin-files");
  list.replaceChildren();
  list.hidden = !folder.active.files.length;
  read("#plugin-play").hidden = !folder.active.files.length;
  for (const plugin of folder.active.files) {
    const row = el("li");
    row.append(el("code", plugin.file), ` · ${plugin.class}`);
    list.append(row);
  }
  renderChecks(read("#folder-results"), state.folderReport?.results);
}

function workflowNotice(message, error = false) {
  const bar = read("#workflow-message");
  bar.textContent = message;
  bar.classList.toggle("error", error);
  bar.hidden = !message;
}

function renderCandidate() {
  const { active, latest, revisions } = state.workflow;
  const key = read("#policy-candidate").value;
  const result = latest?.key === key ? latest : null;
  read("#candidate-info").textContent = revisions[key].description;
  let gate = "Pass all three checks to enable activation.";
  if (key === active) gate = "This revision is already active.";
  else if (result?.passed) gate = "All three checks passed. Review the activation.";
  else if (result) gate = "A failed check prevents activation.";
  read("#candidate-gate").textContent = gate;

  renderChecks(read("#candidate-results"), result?.cases);
}

function renderChecks(results, checks = []) {
  results.replaceChildren();
  results.hidden = !checks.length;
  for (const [index, check] of checks.entries()) {
    const row = el("li", undefined, check.passed ? "candidate-check" : "candidate-check fault");
    const heading = el("h3");
    heading.append(el("span", check.passed ? "Pass" : "Fail", check.passed ? "status-chip" : "status-chip fault"), check.name ?? `Test ${index + 1}`);
    const comparison = el("dl", undefined, "check-values");
    comparison.append(el("dt", "Expected"), el("dd", check.expected), el("dt", "Observed"), el("dd", check.actual));
    const evidence = el("details");
    evidence.append(el("summary", "Request ID"), el("code", check.request_id ?? "Unavailable"));
    row.append(heading, comparison, evidence);
    results.append(row);
  }
}

function renderWorkflow() {
  const { active, previous, revisions, sample } = state.workflow;
  const select = read("#policy-candidate");
  if (!select.options.length) {
    for (const revision of Object.values(revisions)) {
      const option = el("option", revision.name);
      option.value = revision.key;
      select.append(option);
    }
  }
  read("#active-revision").textContent = revisions[active].name;
  read("#active-digest").textContent = `Config ${revisions[active].digest}`;
  read("#previous-revision").textContent = revisions[previous]?.name ?? "None yet";
  read("#previous-digest").textContent = previous ? `Config ${revisions[previous].digest}` : "";
  workflowButtons["rollback-policy"].setAttribute("aria-label", previous ? `Review rollback to ${revisions[previous].name}` : "Review rollback");
  read("#support-sample").textContent = sample;
  renderCandidate();

  const output = read("#support-sample-result");
  output.replaceChildren();
  const run = state.sampleRun;
  if (run?.policy !== active || run.digest !== revisions[active].digest) return;
  const reply = run.response?.choices?.[0]?.message?.content ?? run.response.detail ?? "No reply";
  output.append(el("span", `HTTP ${run.status} · ${duration(run.elapsed_ms)}`, "response-meta"),
                el("pre", reply, run.status >= 400 ? "response-text fault" : "response-text"),
                el("p", `Request ${run.id ?? "unavailable"}`, "response-meta"));
  if (run.id) output.append(inspectLink(run.id));
}

function renderMetrics() {
  const count = state.requests.length;
  const healthy = state.requests.filter((record) => record.status >= 200 && record.status < 300).length;
  const timeouts = state.requests.filter((record) => record.status === 504).length;
  const sorted = state.requests.map((record) => record.elapsed_ms).sort((a, b) => a - b);
  read("#metric-requests").textContent = String(count);
  read("#metric-success").textContent = count ? `${Math.round(healthy / count * 100)}%` : "—";
  read("#metric-latency").textContent = count ? duration(sorted[Math.ceil(count * 0.95) - 1]) : "—";
  read("#metric-timeouts").textContent = String(timeouts);
}

function renderTimeline() {
  const record = state.requests.find((item) => item.id === state.selected);
  const list = read("#hook-list");
  const empty = read("#hook-empty");
  list.replaceChildren();
  for (const button of document.querySelectorAll(".request-button")) {
    const current = button.dataset.id === state.selected;
    button.closest("tr").classList.toggle("selected", current);
    button.setAttribute("aria-pressed", String(current));
  }
  if (!record) {
    read("#hook-subtitle").textContent = "Select a request from the history.";
    empty.hidden = false;
    return;
  }
  read("#hook-subtitle").textContent = `${record.name ?? state.policies[record.policy]?.name} · ${record.id} · config ${record.digest}`;
  const events = record.hooks.filter((hook) => hook.event !== "started");
  empty.hidden = events.length > 0;
  empty.textContent = "No terminal hook events were captured for this request.";
  const outcomes = { completed: "Completed", failed: "Failed", timed_out: "Timed out", cleanup_failed: "Cleanup failed" };
  for (const hook of events) {
    const row = el("li", undefined, hook.event === "completed" ? "" : "fault");
    const label = el("span", hook.plugin);
    label.append(el("small", `${hook.stage === "request" ? "Request" : "Response"} · ${outcomes[hook.event] ?? hook.event}`));
    row.append(label, el("span", duration(hook.elapsed_ms, 3), "timing"));
    list.append(row);
  }
}

function renderHistory() {
  const table = read("#history-body");
  table.replaceChildren();
  if (!state.requests.length) {
    const tr = el("tr");
    const cell = el("td", "No requests yet.", "empty-row");
    cell.colSpan = 4;
    tr.append(cell);
    table.append(tr);
  }
  for (const record of state.requests) {
    const tr = el("tr");
    const button = el("button", record.id.slice(0, 10), "request-button");
    button.type = "button";
    button.dataset.id = record.id;
    button.title = record.id;
    button.setAttribute("aria-label", `Inspect request ${record.id}`);
    button.addEventListener("click", () => {
      state.selected = record.id;
      renderTimeline();
    });
    const first = el("td");
    const result = el("td");
    first.append(button);
    result.append(status(record.status));
    tr.append(first, el("td", record.name ?? state.policies[record.policy]?.name), result, el("td", duration(record.elapsed_ms)));
    table.append(tr);
  }
  renderTimeline();
}

function renderCatalog() {
  const cards = read("#policy-cards");
  cards.replaceChildren();
  for (const policy of Object.values(state.policies)) {
    const card = el("article", undefined, "card policy-card");
    const requests = state.requests.filter((item) => item.policy === policy.key && item.digest === policy.digest);
    const total = requests.length;
    const timedOut = requests.filter((item) => item.status === 504).length;
    const usage = total ? `${total} ${total === 1 ? "request" : "requests"} · ${timedOut} ${timedOut === 1 ? "timeout" : "timeouts"}` : "No requests in this session";
    card.append(el("h3", policy.name), el("p", policy.description), el("div", policy.plugins.join(" → "), "chain"),
                el("p", usage), el("div", `Config ${policy.digest}`, "policy-digest"));
    cards.append(card);
  }
}

function inspectLink(requestId) {
  const inspect = el("a", "Inspect hook timeline", "inspect-link");
  inspect.href = "#hook-title";
  inspect.addEventListener("click", () => {
    state.selected = requestId;
    renderTimeline();
    read("#hook-title").focus({ preventScroll: true });
  });
  return inspect;
}

function renderResponses(action, payload) {
  const responses = read("#response-panels");
  responses.replaceChildren();
  for (const [position, run] of payload.runs.entries()) {
    const fault = run.status >= 400;
    const answer = run.response?.choices?.[0]?.message?.content;
    const changes = Array.isArray(run.response?.plugin_changes)
      ? run.response.plugin_changes.filter((item) => typeof item?.change === "string" && !builtInChanges.has(item.plugin))
      : [];
    const panel = el("section", undefined, "response");
    const heading = el("div", undefined, "response-top");
    const title = action === "drill" ? (position === 0 ? "Slow request" : "Follow-up request") : run.name ?? state.policies[run.policy]?.name;
    heading.append(el("h3", title), status(run.status));
    const body = el("div", undefined, "response-content");
    const label = fault ? "Gateway error" : "Reply from fake model";
    body.append(el("h4", label), el("pre", fault ? (run.response.detail ?? "Request failed") : (answer ?? "No reply"),
                `response-text${fault ? " fault" : changes.length ? " masked" : ""}`));
    for (const change of changes) body.append(el("p", change.change, "change-text"));
    body.append(el("p", `Request ${run.id ?? "unavailable"}`, "response-meta"),
                el("p", `Config ${run.digest} · ${duration(run.elapsed_ms)}`, "response-meta"));
    if (run.response?.plugin_trace?.length) {
      body.append(el("p", `Trace  ${run.response.plugin_trace.join(" → ")}`, "response-meta"));
    }
    if (run.id) body.append(inspectLink(run.id));
    panel.append(heading, body);
    responses.append(panel);
  }

  if (action === "drill") {
    const [slow, next] = payload.runs;
    const expected = slow.status === 504 && payload.health === 200 && next.status === 200;
    read("#result-summary").textContent = "The drill sends a slow request, checks health and sends another request on the same instance.";
    notice(`Slow request HTTP ${slow.status} · health HTTP ${payload.health} · follow-up HTTP ${next.status}.`, !expected);
  } else if (action === "compare") {
    read("#result-summary").textContent = "Both profiles received the same input. The fake model returns the text it received after the request hooks.";
    notice(payload.runs.every((run) => run.status === 200) ? "Both policy requests completed." : "One or more policy requests failed. Inspect the results below.", payload.runs.some((run) => run.status !== 200));
  } else {
    read("#result-summary").textContent = "The response below comes from the running gateway.";
    notice(`Gateway returned HTTP ${payload.runs[0].status}.`, payload.runs[0].status >= 400);
  }
}

async function refresh(preferredRequest) {
  const response = await fetch("/api/state", { cache: "no-store" });
  if (!response.ok) throw new Error("The local console could not read its session state.");
  const snapshot = await response.json();
  state.policies = snapshot.policies;
  state.requests = snapshot.requests;
  state.folder = snapshot.plugin_folder;
  state.workflow = snapshot.support_policy;
  state.selected = preferredRequest ?? state.selected ?? state.requests[0]?.id;
  state.ready = true;
  read("#connection").lastChild.textContent = " Local gateway ready";
  read("#connection").classList.remove("offline");
  read("#release").textContent = snapshot.release;
  read("#source").textContent = `${snapshot.release} · source ${snapshot.source.slice(0, 12)} · isolated local containers`;
  read("#history-scope").textContent = `Last ${snapshot.history_limit} requests from this session. Latency measures HTTP inside the gateway container.`;
  renderFolder();
  renderWorkflow();
  updatePolicyDescription();
  renderMetrics();
  renderHistory();
  renderCatalog();
  setButtons();
}

async function post(action, data) {
  const response = await fetch(`/api/${action}`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Gateway-Console": "demo" },
    body: JSON.stringify(data),
  });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "The local demo could not run this action.");
  return payload;
}

async function performWorkflow(action) {
  if (state.busy || !state.workflow) return;
  const testing = action === "test-policy";
  state.busy = true;
  setButtons();
  workflowNotice(testing ? "Testing the candidate in a separate gateway…" : "Sending the sample to the active policy…");
  try {
    const result = await post(action, testing ? { key: read("#policy-candidate").value } : {});
    if (!testing) state.sampleRun = result.run;
    await refresh(result.run?.id);
    if (testing) {
      const passed = result.cases.filter((check) => check.passed).length;
      workflowNotice(`${passed} of ${result.cases.length} checks passed.`, !result.passed);
    } else {
      workflowNotice("");
    }
  } catch (error) {
    await refresh().catch(() => undefined);
    workflowNotice(error.message || "Check that the local console is running.", true);
  } finally {
    state.busy = false;
    setButtons();
    if (document.activeElement === document.body) {
      const button = workflowButtons[action];
      (button.disabled ? workflowButtons["sample-policy"] : button).focus();
    }
  }
}

function updateCaseMode(fields) {
  const mode = fields.querySelector("select").value;
  const expect = fields.querySelector('[name="expect"]');
  const labels = { contains: "Text to include", exact: "Full expected reply", blocked: "Plugin class that stops the request" };
  fields.querySelector(".expect-label").textContent = labels[mode];
  expect.required = mode !== "contains";
  fields.querySelector(".omit-field").hidden = mode !== "contains";
}

function editFolderCases() {
  state.folderReport = null;
  pluginNotice("");
  renderChecks(read("#folder-results"));
  setFolderButtons();
}

function addFolderCase(example) {
  const cases = read("#folder-cases");
  const first = cases.firstElementChild;
  const empty = first && cases.children.length === 1 && Array.from(first.querySelectorAll("textarea, input")).every((field) => !field.value);
  const fields = example && empty ? first : read("#folder-case-template").content.firstElementChild.cloneNode(true);
  if (!fields.parentElement) cases.append(fields);
  if (example) {
    fields.querySelector('[name="prompt"]').value = "Please summarize ORDER-4096.";
    fields.querySelector('[name="mode"]').value = "contains";
    fields.querySelector('[name="expect"]').value = "[ORDER HIDDEN]";
    fields.querySelector('[name="omit"]').value = "ORDER-4096";
  }
  updateCaseMode(fields);
  editFolderCases();
  return fields.querySelector("textarea");
}

async function testFolder() {
  if (!state.folder || state.busy || !read("#folder-tests").reportValidity()) return;
  const cases = Array.from(read("#folder-cases").children, (fields) => {
    const value = (name) => fields.querySelector(`[name="${name}"]`).value;
    const mode = value("mode");
    return { prompt: value("prompt"), mode, expect: value("expect"), omit: mode === "contains" ? value("omit") : "" };
  });
  state.folderReport = null;
  renderChecks(read("#folder-results"));
  state.busy = true;
  setButtons();
  pluginNotice("Testing a snapshot of the plugin folder…");
  try {
    const report = await post("test-plugins", { cases });
    state.folderReport = report;
    await refresh();
    const passed = report.results.filter((check) => check.passed).length;
    pluginNotice(`${passed} of ${report.results.length} tests passed on config ${report.candidate.digest}.`, !report.passed);
  } catch (error) {
    await refresh().catch(() => undefined);
    pluginNotice(error.message, true);
  } finally {
    state.busy = false;
    setButtons();
    if (document.activeElement === document.body) read("#test-folder").focus();
  }
}

function showReview(plan, scope, trigger) {
  const isRollback = plan.operation === "rollback";
  read("#change-title").textContent = isRollback ? "Review rollback" : "Review activation";
  read("#confirm-change").textContent = isRollback ? "Roll back to previous" : "Activate tested revision";
  const versions = read("#change-versions");
  versions.replaceChildren();
  for (const [label, revision] of [["Active now", plan.before], ["After switching", plan.after]]) {
    const box = el("div");
    box.append(el("h3", label), el("p", `${revision.name} · ${revision.digest}`, "change-revision"),
               el("p", revision.description), el("p", revision.plugins.join(" → "), "chain"));
    versions.append(box);
  }
  const files = read("#change-files");
  files.replaceChildren();
  for (const change of plan.changes) {
    const row = el("li");
    row.append(el("strong", change.kind), " ", el("code", change.name));
    if (change.detail) row.append(` · ${change.detail}`);
    if (change.diff) {
      const details = el("details");
      details.append(el("summary", "View source changes"), el("pre", change.diff, "response-text"));
      row.append(details);
    }
    files.append(row);
  }
  if (!plan.changes.length) files.append(el("li", "The plugin list is the same. Compare the order above."));
  read("#change-checks").replaceChildren(...plan.checks.map((check) => el("li", check)));
  const dialog = read("#change-review");
  dialog.returnValue = "";
  state.review = { token: plan.token, scope, trigger };
  dialog.showModal();
}

async function reviewChange(scope, operation) {
  if (state.busy) return;
  const trigger = document.activeElement;
  const folder = scope === "plugins";
  const report = folder ? pluginNotice : workflowNotice;
  const payload = folder
    ? { operation, generation: state.folder.generation, test_id: state.folderReport?.test_id }
    : { operation, active: state.workflow.active, key: operation === "rollback" ? state.workflow.previous : read("#policy-candidate").value };
  state.busy = true;
  setButtons();
  report("Preparing the change preview…");
  let plan;
  try {
    plan = await post(`review-${scope}`, payload);
    report("");
  } catch (error) {
    await refresh().catch(() => undefined);
    report(error.message, true);
  } finally {
    state.busy = false;
    setButtons();
    if (document.activeElement === document.body) trigger?.focus();
  }
  if (plan) showReview(plan, scope, trigger);
}

async function finishReview() {
  const review = state.review;
  state.review = null;
  if (!review) return;
  if (read("#change-review").returnValue !== "apply") {
    review.trigger?.focus();
    return;
  }
  const folder = review.scope === "plugins";
  const report = folder ? pluginNotice : workflowNotice;
  state.busy = true;
  setButtons();
  report("Running the target revision’s checks before switching…");
  try {
    const result = await post(`apply-${review.scope}`, { token: review.token });
    if (folder) state.folderReport = null;
    else state.sampleRun = null;
    await refresh();
    if (folder) {
      read("#policy").value = result.active.files.length ? "drop-in" : "baseline";
      updatePolicyDescription();
      report(`Config ${result.active.digest} is active. Try it in the playground.`);
    } else {
      report(`${result.active} is active. Run the sample to see the result.`);
    }
  } catch (error) {
    await refresh().catch(() => undefined);
    report(error.message, true);
  } finally {
    state.busy = false;
    setButtons();
    if (document.activeElement === document.body) {
      const next = folder ? read("#test-folder") : workflowButtons["sample-policy"];
      next.focus();
    }
  }
}

async function perform(action) {
  if (state.busy) return;
  const form = read("#run-form");
  if (action !== "drill" && !form.reportValidity()) return;
  const focused = document.activeElement;
  state.busy = true;
  setButtons();
  read("#result-card").setAttribute("aria-busy", "true");
  notice(action === "drill" ? "Running the timeout and recovery check…" : "Sending sample traffic through the gateway…");
  try {
    const payload = await post(action, action === "drill" ? {} : { policy: read("#policy").value, prompt: read("#prompt").value });
    renderResponses(action, payload);
    const selectedRun = action === "drill" ? payload.runs[0] : payload.runs.at(-1);
    await refresh(selectedRun.id);
  } catch (error) {
    notice(error.message || "Check that the local console is running.", true);
  } finally {
    state.busy = false;
    setButtons();
    read("#result-card").setAttribute("aria-busy", "false");
    if (controls.includes(focused) && document.activeElement === document.body) focused.focus();
  }
}

read("#policy").addEventListener("change", updatePolicyDescription);
read("#policy-candidate").addEventListener("change", () => {
  workflowNotice("");
  renderCandidate();
  setButtons();
});
workflowButtons["test-policy"].addEventListener("click", () => performWorkflow("test-policy"));
workflowButtons["sample-policy"].addEventListener("click", () => performWorkflow("sample-policy"));
workflowButtons["activate-policy"].addEventListener("click", () => reviewChange("policy", "activate"));
workflowButtons["rollback-policy"].addEventListener("click", () => reviewChange("policy", "rollback"));
read("#folder-tests").addEventListener("submit", (event) => { event.preventDefault(); testFolder(); });
read("#add-order-test").addEventListener("click", () => addFolderCase(true).focus());
read("#add-folder-test").addEventListener("click", () => addFolderCase(false).focus());
read("#folder-cases").addEventListener("input", (event) => {
  if (event.target.name === "mode") updateCaseMode(event.target.closest("fieldset"));
  editFolderCases();
});
read("#folder-cases").addEventListener("click", (event) => {
  if (!event.target.classList.contains("remove-case")) return;
  event.target.closest("fieldset").remove();
  editFolderCases();
  read("#add-folder-test").focus();
});
read("#review-folder-activation").addEventListener("click", () => reviewChange("plugins", "activate"));
read("#review-folder-rollback").addEventListener("click", () => reviewChange("plugins", "rollback"));
read("#change-review").addEventListener("close", finishReview);
read("#plugin-play").addEventListener("click", () => {
  read("#policy").value = "drop-in";
  updatePolicyDescription();
  read("#prompt").focus({ preventScroll: true });
});
read("#copy-plugin-path").addEventListener("click", async () => {
  const button = read("#copy-plugin-path");
  try {
    await navigator.clipboard.writeText(state.folder.path);
    button.textContent = "Copied";
  } catch {
    const range = document.createRange();
    range.selectNodeContents(read("#plugin-path"));
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
  }
});
read("#run-form").addEventListener("submit", (event) => { event.preventDefault(); perform("run"); });
read("#compare-button").addEventListener("click", () => perform("compare"));
read("#drill-button").addEventListener("click", () => perform("drill"));
addFolderCase(false);
refresh().catch(() => {
  read("#connection").classList.add("offline");
  read("#connection").lastChild.textContent = " Console unavailable";
  const message = "Start the console from the repository root with python3 -m tools.customer_console.serve and reload this page.";
  notice(message, true);
  workflowNotice(message, true);
});
