/* Original local-only EBS registry console. No database or external network client. */
"use strict";

(() => {
  const state = {
    snapshot: null, loadedAt: null, view: "overview", query: "", filter: "all",
    selectedTask: null, activeTab: "summary", artifact: null, artifactKind: "packet",
    taskRequest: 0, refreshing: false, toastTimer: null,
    projectId: new URLSearchParams(location.search).get("project_id") || "pc-poc",
    projects: [], modules: [], nextActions: [], formSubmit: null
  };
  const $ = (id) => document.getElementById(id);
  const routes = {
    overview: ["Overview", "Your implementation, connected to its evidence."],
    environments: ["EBS environments", "Saved connection references and independently observed identity."],
    projects: ["Implementation projects", "Project scope, recorded decisions, and setup intent."],
    workflows: ["Workflows", "Scope, dependencies, approvals and controlled host execution."],
    capabilities: ["Capabilities", "Source coverage, verified adapters and declared execution routes."],
    monitoring: ["Monitoring", "Validation runs and the evidence they actually contain."],
    administration: ["Administration", "Local workspace transport and pilot limitations."]
  };
  const statusColors = { PASS: "green", VERIFIED: "green", DIFFERENT: "amber", MISSING: "red", PARTIAL: "amber", ERROR: "red", UNKNOWN: "", REFERENCE_ONLY: "amber", PENDING_AGENT: "blue", ACCEPTED: "blue", DEFERRED: "", NEEDS_REVIEW: "amber" };
  const labels = { PASS: "Validated", DIFFERENT: "Different", MISSING: "Missing", PARTIAL: "Partial", UNKNOWN: "Not checked", ERROR: "Check error", VERIFIED: "Identity verified", REFERENCE_ONLY: "Reference only", PENDING_AGENT: "Pending agent", NEEDS_REVIEW: "Needs review" };

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }
  function append(parent, ...children) {
    for (const child of children.flat(Infinity)) {
      if (child !== null && child !== undefined) parent.append(child.nodeType ? child : document.createTextNode(String(child)));
    }
    return parent;
  }
  function icon(name) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
    svg.setAttribute("aria-hidden", "true");
    use.setAttribute("href", `#i-${name}`);
    svg.append(use);
    return svg;
  }
  function button(text, className, action, iconName) {
    const node = el("button", className || "button secondary");
    node.type = "button";
    if (iconName) node.append(icon(iconName));
    node.append(document.createTextNode(text));
    if (action) node.addEventListener("click", action);
    return node;
  }
  function badge(value, explicitColor) {
    const raw = typeof value === "string" ? value : display(value);
    const key = raw.toUpperCase();
    return el("span", `badge ${explicitColor === undefined ? (statusColors[key] || "") : explicitColor}`, labels[key] || human(raw));
  }
  function human(value) {
    return String(value == null ? "Not recorded" : value).replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
  }
  function display(value) {
    if (value === null || value === undefined || value === "") return "Not recorded";
    if (typeof value === "boolean") return value ? "Yes" : "No";
    if (typeof value === "object") return JSON.stringify(redact(value), null, 2);
    return String(value);
  }
  function redact(value) {
    if (Array.isArray(value)) return value.map(redact);
    if (value && typeof value === "object") {
      const result = {};
      for (const [key, item] of Object.entries(value)) result[key] = /password|secret|authorization|access_token|refresh_token|cookie|credential/i.test(key) ? "[redacted]" : redact(item);
      return result;
    }
    return value;
  }
  function date(value) {
    if (!value) return "No fresh evidence";
    const parsed = new Date(value);
    if (Number.isNaN(parsed.getTime())) return String(value);
    return new Intl.DateTimeFormat("en-IN", { day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false, timeZone: "Asia/Kolkata" }).format(parsed) + " IST";
  }
  function observation(task) { return task.observation && typeof task.observation === "object" ? task.observation : { status: "UNKNOWN" }; }
  function taskStatus(task) { return String(observation(task).status || "UNKNOWN").toUpperCase(); }
  function workflowTask(task) { return task.workflow || state.snapshot?.workflow?.tasks?.[task.task_id] || {}; }
  function workflow() { return state.snapshot?.workflow || {}; }
  function tasks() { return Array.isArray(state.snapshot?.tasks) ? state.snapshot.tasks : []; }
  function list(value) { return Array.isArray(value) ? value : []; }
  function notice(text, kind = "") {
    const node = $("notice");
    node.textContent = text;
    node.className = `notice ${kind}`;
    node.hidden = !text;
  }
  function toast(text) {
    clearTimeout(state.toastTimer);
    $("toast").textContent = text;
    $("toast").hidden = false;
    state.toastTimer = setTimeout(() => { $("toast").hidden = true; }, 5000);
  }
  async function api(path, body) {
    const globalPath = ["/api/projects", "/api/modules", "/api/health"].includes(path.split("?")[0]);
    const scopedPath = globalPath ? path : `${path}${path.includes("?") ? "&" : "?"}project_id=${encodeURIComponent(state.projectId)}`;
    const response = await fetch(scopedPath, { method: body === undefined ? "GET" : "POST", cache: "no-store", headers: { Accept: "application/json", ...(body === undefined ? {} : { "Content-Type": "application/json" }) }, ...(body === undefined ? {} : { body: JSON.stringify(body) }) });
    let payload;
    try { payload = await response.json(); } catch (_) { throw new Error(`The local service returned an unreadable response (HTTP ${response.status}).`); }
    if (!response.ok) {
      const detail = payload?.error?.message || payload?.error || payload?.message || `HTTP ${response.status}`;
      throw new Error(typeof detail === "string" ? detail.slice(0, 500) : `The local service rejected this request (HTTP ${response.status}).`);
    }
    return payload;
  }
  async function busy(node, action) {
    if (node.disabled) return;
    node.disabled = true;
    node.setAttribute("aria-busy", "true");
    try { await action(); }
    catch (error) { toast(error.message || "The request could not be completed."); }
    finally { node.disabled = false; node.removeAttribute("aria-busy"); }
  }
  function panel(title, subtitle) {
    const section = el("section", "panel");
    const head = el("div", "panel-header");
    const titleWrap = el("div");
    append(titleWrap, el("h2", "", title), subtitle ? el("p", "", subtitle) : null);
    head.append(titleWrap);
    section.append(head);
    return { section, head, body: append(section, el("div", "panel-body")).lastElementChild };
  }
  function facts(entries) {
    const dl = el("dl", "facts");
    for (const [key, value] of entries) append(dl, el("dt", "", key), append(el("dd"), value && value.nodeType ? value : display(value)));
    return dl;
  }
  function table(headers, className = "") {
    const wrap = el("div", "table-wrap");
    const tbl = el("table", className);
    const head = el("thead");
    const row = el("tr");
    for (const label of headers) { const th = el("th", "", label); th.scope = "col"; row.append(th); }
    head.append(row);
    const body = el("tbody");
    append(tbl, head, body);
    wrap.append(tbl);
    return { wrap, table: tbl, body };
  }
  function empty(message) { return el("div", "empty-inline", message); }
  function note(text) { return el("div", "section-note", text); }
  function link(label, route) {
    const a = el("a", "small-link", label);
    a.href = `#${route}`;
    a.append(icon("arrow"));
    return a;
  }
  function setRoute() {
    const name = location.hash.slice(1).split("/")[0] || "overview";
    state.view = Object.hasOwn(routes, name) ? name : "overview";
    for (const item of $("navigation").querySelectorAll("a[data-view]")) {
      if (item.dataset.view === state.view) item.setAttribute("aria-current", "page"); else item.removeAttribute("aria-current");
    }
    $("sidebar").classList.remove("open");
    $("menuButton").setAttribute("aria-expanded", "false");
    const [title, subtitle] = routes[state.view];
    $("pageTitle").textContent = title;
    $("pageSubtitle").textContent = subtitle;
    $("breadcrumb").textContent = `WORKSPACE / ${title.toUpperCase()}`;
    if (state.snapshot) renderView();
  }
  function renderConnection() {
    const env = state.snapshot.environment || {};
    const verification = env.verification || {};
    const strip = $("connectionStrip");
    strip.replaceChildren();
    const left = append(el("div", "connection-left"), icon("server"), el("span", "environment-name", env.label || env.environment_id || "Environment not recorded"), el("span", "connection-divider", "/"), el("span", "", `Connection reference: ${env.connection_name || "Not recorded"}`));
    const right = append(el("div", "connection-right"), badge(verification.status || "REFERENCE_ONLY"), el("span", "", verification.checked_at ? date(verification.checked_at) : "Fresh identity evidence has not been supplied"));
    append(strip, left, right);
    strip.hidden = false;
  }
  function renderView() {
    const content = $("viewContent");
    content.replaceChildren();
    const renderers = { overview: renderOverview, environments: renderEnvironments, projects: renderProjects, workflows: renderWorkflows, capabilities: renderCapabilities, monitoring: renderMonitoring, administration: renderAdministration };
    content.append(renderers[state.view]());
    content.setAttribute("aria-busy", "false");
  }
  function metrics() {
    const summary = state.snapshot.summary || {};
    const definitions = [
      ["Setup tasks", summary.tasks_total ?? tasks().length, "Workbook scope", "layers", ""],
      ["Validated", summary.validated ?? tasks().filter(t => taskStatus(t) === "PASS").length, "Recorded live observations", "check", "green"],
      ["Partial checks", summary.partial ?? tasks().filter(t => taskStatus(t) === "PARTIAL").length, "Task scope remains incomplete", "document", "amber"],
      ["Need attention", summary.needs_attention ?? tasks().filter(t => ["MISSING", "DIFFERENT", "ERROR"].includes(taskStatus(t))).length, "Differences and check errors", "pulse", "amber"],
      ["Not checked", summary.unknown ?? tasks().filter(t => taskStatus(t) === "UNKNOWN").length, "No conclusive observation", "document", "blue"],
      ["Evidence runs", summary.runs ?? list(state.snapshot.runs).length, "Recorded run history", "flow", ""]
    ];
    const grid = el("section", "metrics");
    grid.setAttribute("aria-label", "Project evidence summary");
    for (const [label, value, foot, iconName, color] of definitions) {
      const top = append(el("div", "metric-top"), el("span", "", label), append(el("span", "metric-symbol"), icon(iconName)));
      grid.append(append(el("div", `metric-card ${color}`), top, el("strong", "metric-value", value), el("span", "metric-foot", foot)));
    }
    return grid;
  }
  function renderOverview() {
    const root = el("div");
    const hero = el("section", "overview-hero");
    const heroText = append(el("div"), el("div", "hero-kicker", "EBS SCM · IMPLEMENTATION WORKSPACE"), el("h2", "", state.snapshot.project?.name || "Setup intent, execution, and evidence."), el("p", "", state.snapshot.project?.objective || "Scope the implementation, resolve inputs and dependencies, then use approval-bound host handoffs. Live evidence stays distinct from workbook and workflow status."));
    append(hero, heroText, append(el("div", "hero-emblem"), icon("layers")));
    const workbench = renderWorkbench();
    const aside = append(el("aside", "aside-stack"), renderReadiness(), renderSteps());
    const actions = append(el("div", "workspace-actions"), button("Add setup task", "button secondary", () => taskForm()), button("Prevalidate scope", "button secondary", prevalidationForm), button("Build dependency plan", "button secondary", buildDependencyPlan), button("Resume project", "button secondary", resumeProject));
    append(root, hero, actions, metrics(), append(el("div", "section-grid"), workbench, aside));
    return root;
  }
  function renderWorkbench() {
    const p = panel("Setup workbench", "Browse the pilot catalog and inspect source records.");
    p.body.remove();
    p.head.append(button("Add task", "button secondary", () => taskForm()));
    const toolbar = el("div", "task-toolbar");
    const filters = el("div", "segmented");
    filters.setAttribute("role", "group");
    filters.setAttribute("aria-label", "Filter tasks by observation");
    for (const [value, label] of [["all", "All tasks"], ["partial", "Partial checks"], ["attention", "Need attention"], ["unknown", "Not checked"]]) {
      const b = button(label, state.filter === value ? "active" : "", () => { state.filter = value; renderView(); });
      b.setAttribute("aria-pressed", String(state.filter === value));
      filters.append(b);
    }
    const search = el("label", "search-wrap");
    const input = el("input");
    input.type = "search";
    input.placeholder = "Find a setup task…";
    input.setAttribute("aria-label", "Search setup tasks");
    input.value = state.query;
    const holder = el("div");
    const count = el("div", "table-footer");
    input.addEventListener("input", () => { state.query = input.value; renderTaskRows(holder, count); });
    append(search, icon("search"), input);
    append(toolbar, filters, search);
    append(p.section, toolbar, holder, count);
    renderTaskRows(holder, count);
    return p.section;
  }
  function renderTaskRows(holder, count) {
    const query = state.query.trim().toLowerCase();
    const filtered = tasks().filter(task => {
      const status = taskStatus(task);
      const included = state.filter === "all"
        || (state.filter === "partial" && status === "PARTIAL")
        || (state.filter === "unknown" && status === "UNKNOWN")
        || (state.filter === "attention" && ["MISSING", "DIFFERENT", "ERROR"].includes(status));
      return included && (!query || [task.title, task.task_id, task.phase, task.detail_tab, task.support_classification].join(" ").toLowerCase().includes(query));
    });
    holder.replaceChildren();
    const t = table(["Setup task", "Phase", "Live observation", "Support", ""], "task-table");
    for (const task of filtered) {
      const row = el("tr");
      const title = button(task.title || task.task_id, "task-open", () => openTask(task.task_id));
      const workflow = workflowTask(task);
      const taskCell = append(el("td", "task-name"), title, el("span", "task-code", task.task_id), el("div", "cell-subtext", `Workflow: ${human(workflow.status || "not_started")}${workflow.owner ? ` · ${workflow.owner}` : ""}`));
      const obs = observation(task);
      const observationCell = append(el("td"), badge(taskStatus(task)), el("div", "cell-subtext", obs.checked_at ? date(obs.checked_at) : "No live evidence"));
      const support = append(el("td"), badge(task.support_classification || "Unclassified", ""));
      const action = button("", "row-action", () => openTask(task.task_id), "arrow");
      action.setAttribute("aria-label", `Inspect ${task.title || task.task_id}`);
      append(row, taskCell, el("td", "phase-label", task.phase || "Not recorded"), observationCell, support, append(el("td"), action));
      t.body.append(row);
    }
    holder.append(filtered.length ? t.wrap : empty("No tasks match this filter. Try another status or search term."));
    count.textContent = `Showing ${filtered.length} of ${tasks().length} tasks · Workbook completion does not establish live setup completion.`;
  }
  function renderReadiness() {
    const p = panel("Evidence coverage");
    p.body.className = "readiness-body";
    const total = tasks().length;
    const checked = tasks().filter(t => observation(t).checked_at && taskStatus(t) !== "UNKNOWN").length;
    const percent = total ? Math.round(100 * checked / total) : 0;
    const progress = el("progress", "readiness-progress");
    progress.max = Math.max(total, 1);
    progress.value = checked;
    progress.setAttribute("aria-label", `${checked} of ${total} tasks have timestamped observations`);
    append(p.body, append(el("div", "readiness-label"), el("span", "", "Tasks with observations"), el("strong", "", `${percent}%`)), progress);
    const env = state.snapshot.environment || {};
    const factsRoot = el("div", "fact-list");
    for (const [label, value] of [["Environment", env.label || env.environment_id || "Not set"], ["Modules", list(state.snapshot.project?.module_ids).join(", ") || state.snapshot.project?.module_id || "Not recorded"], ["Decisions", list(state.snapshot.decisions).length], ["Execution", "Authorized host handoff"]]) append(factsRoot, append(el("div", "mini-fact"), el("span", "", label), el("strong", "", value)));
    append(p.body, factsRoot, el("p", "readiness-note", "Coverage describes recorded evidence, not production readiness or a functional sign-off."));
    return p.section;
  }
  function renderSteps() {
    const p = panel("From intent to evidence");
    p.body.className = "steps";
    const definitions = [["Prepare a packet", "Review task-scoped queries and the expected environment."], ["Validate through SQLcl", "The host agent proves identity and runs the approved read-only checks."], ["Review observations", "Inspect ingested evidence, differences, and unresolved inputs."]];
    definitions.forEach(([title, detail], index) => append(p.body, append(el("div", "step"), el("span", "step-number", index + 1), append(el("div"), el("h3", "", title), el("p", "", detail)))));
    return p.section;
  }
  function objectFacts(value) {
    if (!value || typeof value !== "object" || !Object.keys(value).length) return empty("No identity values are recorded.");
    return facts(Object.entries(redact(value)).map(([key, item]) => [human(key), item]));
  }
  function renderEnvironments() {
    const env = state.snapshot.environment || {};
    const verification = env.verification || {};
    const root = el("div", "content-stack");
    const card = el("section", "panel environment-card");
    append(card, el("h2", "", env.label || "Environment reference"), el("div", "environment-id", env.environment_id || "No environment ID"), facts([["Connection name", env.connection_name], ["Reference type", "Saved reference only; not a connected session"], ["Identity evidence", badge(verification.status || "REFERENCE_ONLY")], ["Evidence timestamp", verification.checked_at ? date(verification.checked_at) : "No fresh identity evidence supplied"]]));
    card.append(button("Save expected target reference", "button primary", environmentForm));
    const expected = panel("Expected identity", "Saved configuration reference. These values are not live proof.");
    expected.body.append(objectFacts(env.expected_identity));
    const observed = panel("Observed identity", verification.checked_at ? `Evidence checked ${date(verification.checked_at)}` : "No fresh identity evidence has been ingested.");
    observed.body.append(verification.identity ? objectFacts(verification.identity) : empty("Run target identity checks through the host SQLcl workflow, then ingest the resulting evidence."));
    if (verification.source) observed.body.append(el("p", "record-note", `Source: ${display(verification.source)}`));
    append(root, card, append(el("div", "two-columns"), expected.section, observed.section), note("This view does not connect to EBS or provide credentials. A saved connection name must be cross-checked against fresh database and release evidence before validation."));
    return root;
  }
  function renderProjects() {
    const root = el("div", "content-stack");
    const project = state.snapshot.project || {};
    const p = panel(project.name || "Implementation project", "Current local project scope");
    p.head.append(button("New project", "button primary", projectForm));
    p.body.append(facts([["Project ID", project.project_id], ["Environment", project.environment_id], ["Modules", list(project.module_ids).join(", ") || project.module_id], ["Project workflow", human(workflow().project_status || project.status || "not_started")], ["Objective", project.objective], ["Setup tasks", tasks().length], ["EBS execution", "Approval-bound host handoff; never dispatched by this browser"]]));
    const actions = append(el("div", "workspace-actions"), button("Update scope / intake", "button secondary", intakeForm), button("Create project artifact", "button secondary", artifactForm), button("Add setup task", "button secondary", () => taskForm()), button("Resume project", "button secondary", resumeProject), button("Review project completion", "button secondary", projectCompletionForm));
    p.body.append(actions);
    const artifacts = panel("Project artifacts", "Requirements, baselines, fit-gap, blueprints, test plans and handover records.");
    artifacts.body.append(renderArtifactList(list(workflow().artifacts)));
    const decisions = panel("Decision register", "Local review decisions do not authorize an EBS change.");
    decisions.body.append(renderDecisionList(list(state.snapshot.decisions)));
    append(root, p.section, artifacts.section, decisions.section);
    return root;
  }
  function renderWorkflows() {
    const root = el("div", "content-stack");
    const workbookReview = state.snapshot.project?.scope?.review_kind === "pc-v4-workbook-review";
    if (workbookReview) {
      root.append(note("Review the workbook sequence, click any task for its setup inputs and route, and record decisions locally."));
    } else {
      root.append(note("Project scope, plans, approvals and execution handoffs share one lifecycle. The authorized host performs any live EBS operation. Issuing a handoff packet is not evidence that EBS executed it."));
      root.append(append(el("div", "workspace-actions"), button("Update scope / intake", "button secondary", intakeForm), button("Prevalidate scope", "button secondary", prevalidationForm), button("Build dependency plan", "button primary", buildDependencyPlan), button("Request execution approval", "button secondary", () => approvalRequestForm()), button("Resume project", "button secondary", resumeProject)));
    }
    const p = panel("Implementation lifecycle", "Scope → prevalidation → dependency plan → approval → host execution → postvalidation");
    const steps = el("div", "steps");
    [["Scope and resolve inputs", "Capture requirements, assumptions, source references and applicable modules. Check local inputs or record a scoped skip."], ["Plan dependencies", "Review the ordered tasks, unsupported routes, missing prerequisites and cycles before requesting execution."], ["Review exact authorization", "An approval binds the target, project revision, task scope and immutable payload. A declared reviewer is consent metadata, not authenticated identity."], ["Issue one host handoff", "Consume an approved request to prepare a host execution packet. Record the actual outcome; uncertain dispatch must be reconciled before retry."], ["Postvalidate and resume", "Use a validation run or evidence-backed manual review. Workflow completion and database assertion outcomes remain separate."]].forEach(([title, text], i) => append(steps, append(el("div", "step"), el("span", "step-number", i + 1), append(el("div"), el("h3", "", title), el("p", "", text)))));
    p.body.append(steps);
    const pre = panel("Scope prevalidation", "Local checks do not query EBS or waive execution gates.");
    pre.body.append(workflow().prevalidation ? jsonDetails(workflow().prevalidation, "Inspect prevalidation") : empty("No scope prevalidation or scoped skip has been recorded."));
    const plan = panel("Dependency plan", "The plan belongs to its recorded project revision.");
    plan.body.append(workflow().plan ? jsonDetails(workflow().plan, "Inspect plan and gaps") : empty("Build a dependency plan after reviewing the task scope."));
    const dependencies = panel(workbookReview ? "V4 setup task sequence" : "Task dependencies", workbookReview ? "V4 dependencies determine the setup order. BR100 steps trace the design." : "Review the declared task prerequisites.");
    const t = table(workbookReview ? ["Sequence", "Task", "V4 prerequisites", "BR100 design step", "V4 route cells"] : ["Task", "Declared dependencies"]);
    for (const task of tasks()) {
      const taskCell = append(el("td"), button(`${task.task_id} · ${task.title || "Setup task"}`, "task-open", () => openTask(task.task_id)));
      const deps = el("td", "word-break", list(task.dependencies).length ? list(task.dependencies).map(display).join(", ") : "None recorded");
      const design = task.br100 ? `${task.br100.step_id} · ${human(task.mapping_relationship)}` : "V4 only";
      const row = workbookReview
        ? append(el("tr"), el("td", "", task.sequence), taskCell, deps, el("td", "", design), el("td", "source-ref", task.operational_baseline?.api_columns || "—"))
        : append(el("tr"), taskCell, deps);
      t.body.append(row);
    }
    dependencies.body.append(t.wrap);
    if (workbookReview) {
      const differences = panel("Workbook decisions to review");
      const notes = new Map();
      for (const task of tasks()) for (const item of list(task.review_notes)) notes.set(item.configuration_cell, item);
      const items = el("ul", "plain-list");
      for (const item of notes.values()) items.append(el("li", "", `${list(item.task_ids).join(", ")} · ${item.note}`));
      differences.body.append(items);
      append(root, dependencies.section, differences.section, plan.section);
    } else append(root, p.section, append(el("div", "two-columns"), pre.section, plan.section), renderApprovals(), renderExecutions(), dependencies.section);
    return root;
  }
  function renderCapabilities() {
    const root = el("div", "content-stack");
    root.append(note("Source guidance, executable adapters and authorization are distinct. A listed API is not proof of installed release support. Any configuration route needs target-verified support evidence and an exact approval-bound host handoff."));
    const p = panel("Task capabilities", "Validation and execution are separate capabilities.");
    p.body.remove();
    const t = table(["Task", "Read-only capability", "Automatic writer", "Support classification", "API metadata"]);
    for (const task of tasks()) {
      const capability = task.capability || {};
      append(t.body, append(el("tr"), append(el("td"), button(task.title || task.task_id, "task-open", () => openTask(task.task_id))), el("td", "word-break", display(capability.read_only)), el("td", "word-break", display(capability.execution)), append(el("td"), badge(task.support_classification || "Unclassified")), el("td", "", task.api_available === true ? "Listed as available" : task.api_available === false ? "Not available" : display(task.api_available))));
    }
    p.section.append(tasks().length ? t.wrap : empty("No task capabilities are recorded."));
    root.append(p.section);
    if (list(state.snapshot.capabilities).length) {
      const extras = panel("Registry capability metadata");
      extras.body.append(append(el("pre", "json-view"), JSON.stringify(redact(state.snapshot.capabilities), null, 2)));
      root.append(extras.section);
    }
    return root;
  }
  function renderMonitoring() {
    const root = el("div", "content-stack");
    root.append(note("Planning events and issued packets are distinct from dispatched EBS operations and verified outcomes. Unknown execution outcomes block automatic retry."));
    root.append(renderExecutions());
    const p = panel("Evidence runs", "Newest and historical entries supplied by the local project service.");
    const runs = list(state.snapshot.runs);
    if (!runs.length) p.body.append(empty("No evidence runs have been recorded. Prepare a validation packet to begin the host SQLcl workflow."));
    else {
      const stack = el("div", "activity-list");
      for (const run of runs) {
        const main = append(el("div"), el("h3", "", run.title || run.run_id || run.packet_id || "Evidence run"), el("p", "", run.message || run.summary || run.status || "Result metadata supplied"), el("time", "", date(run.checked_at || run.completed_at || run.created_at || run.timestamp)));
        const details = el("details");
        details.append(el("summary", "small-link", "Inspect run metadata"));
        details.append(el("pre", "json-view", JSON.stringify(redact(run), null, 2)));
        main.append(details);
        append(stack, append(el("article", "activity"), append(el("span", "activity-icon"), icon("document")), main));
      }
      p.body.append(stack);
    }
    root.append(p.section);
    return root;
  }
  function renderAdministration() {
    const root = el("div", "content-stack");
    const p = panel("Transport and execution", "Shared EBS lifecycle boundaries");
    p.body.append(facts([["Console service", "Local project, scope, task, approval, handoff and evidence API"], ["Live EBS operations", "External authorized host through task-declared SQLcl, concurrent request, FNDLOAD, interface or manual route"], ["Browser database access", "None"], ["Configuration control", "Immutable approval binding, one-use handoff, actual receipt, postvalidation"], ["Saved decisions", "Local review metadata; separate from exact execution approvals"], ["Reviewer identity", "Declared actor metadata is not authenticated owner identity"], ["Credentials", "No credential editor or password fields in this console"]]));
    const limitations = panel("What the console can establish");
    const ul = el("ul", "plain-list");
    for (const text of ["Workbook, task workflow and live observation statuses are separate.", "A saved environment reference does not establish an authenticated session or current target identity.", "Preparing a plan, approval or execution packet does not dispatch an EBS operation.", "An approved request is scoped to its binding; changed inputs or project revisions require a fresh review.", "Missing evidence and unsupported task adapters remain explicit gaps; a module catalog entry is not an implemented writer.", "Unknown execution receipts require reconciliation; the browser does not retry the operation.", "Postvalidation requires actual evidence. Manual review does not become a database PASS."]) ul.append(el("li", "", text));
    limitations.body.append(ul);
    append(root, p.section, limitations.section, note("Visual research reference: Oracle Fusion Setup and Configuration Registry hierarchy browser. Oracle reference material is licensed under UPL Version 1.0. This EBS console is an original local implementation."));
    return root;
  }
  function jsonDetails(value, title = "Inspect metadata") {
    const details = el("details", "metadata-details");
    append(details, el("summary", "", title), el("pre", "json-view", JSON.stringify(redact(value), null, 2)));
    return details;
  }
  function renderArtifactList(artifacts) {
    if (!artifacts.length) return empty("No lifecycle artifacts have been recorded for this project.");
    const root = el("div", "activity-list");
    for (const artifact of artifacts) {
      const body = append(el("div"), el("h3", "", human(artifact.kind || artifact.artifact_type || "Project artifact")), el("p", "mono", artifact.artifact_id || artifact.path || ""), el("time", "", date(artifact.created_at || artifact.recorded_at)), jsonDetails(artifact, "Inspect source and content"));
      root.append(append(el("article", "activity"), append(el("span", "activity-icon"), icon("document")), body));
    }
    return root;
  }
  function renderApprovals() {
    const p = panel("Execution approvals", "Exact binding and declared reviewer; separate from local review decisions.");
    const items = list(workflow().approvals);
    if (!items.length) { p.body.append(empty("No execution approvals have been requested.")); return p.section; }
    for (const item of items) {
      const status = String(item.status || "requested").toLowerCase();
      const card = el("article", "lifecycle-card");
      append(card, append(el("div", "lifecycle-card-title"), el("h3", "mono", item.approval_id || "Approval"), badge(status, status === "approved" ? "green" : status === "requested" ? "amber" : "")), facts([["Operation", item.operation], ["Tasks", list(item.task_ids).join(", ")], ["Target", display(item.environment || item.target)], ["Binding SHA-256", item.binding_sha256]]), jsonDetails(item, "Review exact approval payload"));
      const actions = el("div", "workspace-actions");
      if (status === "requested") actions.append(button("Review and decide", "button primary", () => approvalDecisionForm(item)));
      if (status === "approved") actions.append(button("Prepare one host handoff", "button primary", event => busy(event.currentTarget, () => prepareExecution(item))));
      if (status === "consumed") actions.append(el("p", "record-note", "This approval has been consumed. Inspect its execution record before any further action."));
      card.append(actions);
      p.body.append(card);
    }
    return p.section;
  }
  function renderExecutions() {
    const p = panel("Host execution journal", "Issued handoffs, actual receipts and unresolved outcomes.");
    const items = list(workflow().executions);
    if (!items.length) { p.body.append(empty("No host execution handoffs have been prepared. Approval preparation alone does not execute EBS.")); return p.section; }
    for (const item of items) {
      const status = String(item.status || "unknown").toLowerCase();
      const card = el("article", "lifecycle-card");
      append(card, append(el("div", "lifecycle-card-title"), el("h3", "mono", item.execution_id || "Execution"), badge(status, status === "succeeded" ? "green" : status === "unknown" ? "red" : "blue")), facts([["Approval", item.approval_id], ["Tasks", list(item.task_ids || item.packet?.task_ids).join(", ")], ["Route", item.route || item.packet?.route || item.packet?.payload?.route], ["Prepared at", item.created_at || item.prepared_at ? date(item.created_at || item.prepared_at) : "Not recorded"]]), jsonDetails(item, "Inspect handoff and receipt"));
      const actions = el("div", "workspace-actions");
      actions.append(button("View / download handoff", "button secondary", () => showArtifact(item, "execution")));
      if (["prepared", "submitted", "running"].includes(status)) actions.append(button(status === "prepared" ? "Record actual host receipt" : "Record observed request progress", "button primary", () => executionReceiptForm(item)));
      if (status === "unknown") card.append(note("Outcome unknown. Do not replay this handoff. Reconcile the target and request identifiers through the host before requesting any new action."));
      if (status === "succeeded" || status === "validation_pending") card.append(el("p", "record-note", "The host reported success. Each affected task still needs current postvalidation before completion."));
      card.append(actions);
      p.body.append(card);
    }
    return p.section;
  }
  function moduleOptions() {
    const rows = state.modules.length ? state.modules : list(state.snapshot?.project?.module_ids).map(module_id => ({ module_id, name: module_id }));
    if (!rows.length && state.snapshot?.project?.module_id) rows.push({ module_id: state.snapshot.project.module_id, name: state.snapshot.project.module_id });
    return rows.map(module => [module.module_id || module.id || module.code, module.name || module.label || module.title || module.module_id || module.id]);
  }
  function openForm({ title, kicker = "LOCAL PROJECT WORKFLOW", fields, submitLabel = "Save", intro, context, noteText, onSubmit }) {
    $("workspaceDialogTitle").textContent = title;
    $("workspaceDialogKicker").textContent = kicker;
    $("submitWorkspaceButton").textContent = submitLabel;
    $("submitWorkspaceButton").disabled = false;
    $("workspaceFormNote").textContent = noteText || "This records local project state. It does not dispatch an EBS operation.";
    const body = $("workspaceFormBody");
    body.replaceChildren();
    if (intro) body.append(note(intro));
    if (context) body.append(jsonDetails(context, "Exact scope and immutable review content"));
    const grid = el("div", "workspace-form-grid");
    const readers = [];
    for (const field of fields) {
      const wrapper = el(field.type === "modules" ? "fieldset" : "label", `workspace-field ${field.wide ? "wide" : ""}`);
      wrapper.append(el(field.type === "modules" ? "legend" : "span", "", field.label + (field.required ? " *" : "")));
      let input;
      if (field.type === "modules") {
        input = el("div", "module-choices");
        for (const [value, label] of field.options || moduleOptions()) {
          const check = el("input"); check.type = "checkbox"; check.value = value; check.checked = list(field.value).includes(value);
          input.append(append(el("label", "module-choice"), check, el("span", "", label)));
        }
        readers.push(() => { const value = [...input.querySelectorAll("input:checked")].map(node => node.value); if (field.required && !value.length) throw new Error(`Choose at least one ${field.label.toLowerCase()}.`); return [field.name, value]; });
      } else {
        input = el(field.type === "json" || field.type === "textarea" ? "textarea" : field.type === "select" ? "select" : "input");
        input.name = field.name;
        input.required = !!field.required;
        if (field.type === "select") {
          for (const [value, label] of field.options || []) { const option = el("option", "", label); option.value = value; input.append(option); }
        } else if (input.tagName === "INPUT") input.type = field.type === "csv" ? "text" : field.type || "text";
        if (input.tagName === "TEXTAREA") input.rows = field.rows || (field.type === "json" ? 6 : 3);
        input.value = field.type === "json" ? JSON.stringify(field.value ?? {}, null, 2) : field.value ?? "";
        if (field.placeholder) input.placeholder = field.placeholder;
        if (field.readOnly) input.readOnly = true;
        if (field.pattern) input.pattern = field.pattern;
        if (field.type === "json") input.classList.add("json-input");
        readers.push(() => {
          const raw = input.value.trim();
          if (field.type === "json") { try { return [field.name, JSON.parse(raw || (Array.isArray(field.value) ? "[]" : "{}"))]; } catch (_) { input.focus(); throw new Error(`${field.label} must contain valid JSON.`); } }
          if (field.type === "csv") return [field.name, raw ? raw.split(",").map(v => v.trim()).filter(Boolean) : []];
          return [field.name, raw];
        });
      }
      wrapper.append(input);
      if (field.help) wrapper.append(el("small", "", field.help));
      grid.append(wrapper);
    }
    body.append(grid);
    state.formSubmit = async () => { const values = Object.fromEntries(readers.map(read => read())); await onSubmit(values); };
    showDialog($("workspaceDialog"));
  }
  async function saveFormAction(path, values, success) {
    const result = await api(path, values);
    $("workspaceDialog").close();
    await refresh();
    toast(success);
    return result;
  }
  function projectForm() {
    if (!moduleOptions().length) { toast("The module catalog is unavailable. Refresh the local service before creating a project."); return; }
    openForm({ title: "Create implementation project", submitLabel: "Create project", intro: "Create a separate local project. Source guidance and validated execution adapters remain distinct for every module.", fields: [
      { name: "project_id", label: "Project ID", required: true, placeholder: "customer-scm-phase1", help: "Use a stable, unique project identifier." },
      { name: "name", label: "Project name", required: true },
      { name: "objective", label: "Implementation objective", type: "textarea", wide: true, required: true },
      { name: "module_ids", label: "Modules", type: "modules", wide: true, required: true, value: [] },
      { name: "customer", label: "Customer / organization" },
      { name: "scope", label: "Scope metadata", type: "json", wide: true, value: {}, help: "Optional local scope data; do not include credentials." }
    ], onSubmit: async values => {
      const reply = await api("/api/projects", values);
      const project = reply.project || reply;
      state.projectId = project.project_id || values.project_id;
      $("workspaceDialog").close();
      await refresh();
      toast("Implementation project created and selected.");
    }});
  }
  function environmentForm() {
    const env = state.snapshot.environment || {};
    const keys = ["db_name", "instance_name", "service_name", "session_user", "current_schema", "ebs_release"];
    openForm({ title: "Save expected EBS target reference", submitLabel: "Save reference only", intro: "Pin the intended target and an existing saved SQLcl alias. This does not connect, store credentials or verify identity. Saving resets identity evidence to Reference only and invalidates dependent readiness and approvals. Issued or uncertain handoffs must be reconciled first.", fields: [
      { name: "environment_id", label: "Environment ID", required: true, value: env.environment_id === "unconfigured" ? "" : env.environment_id || "" },
      { name: "label", label: "Environment label", required: true, value: env.label || "" },
      { name: "connection_name", label: "Existing saved SQLcl connection alias", required: true, value: env.connection_name || "", wide: true, help: "Alias only. Never enter a password, connection string or credential." },
      ...keys.map(key => ({ name: key, label: `Expected ${human(key)}`, required: true, value: env.expected_identity?.[key] || "", help: "Intended reference value; not an observed connection result." })),
      { name: "scope", label: "Expected EBS business scope", type: "json", value: env.scope || {}, wide: true, help: "Optional operating unit, responsibility or organization scope. These declarations do not initialize or prove an EBS session context." }
    ], noteText: "The service stores a credential-free expected reference with REFERENCE_ONLY status. Fresh host evidence is still required.", onSubmit: async values => {
      const expected_identity = Object.fromEntries(keys.map(key => [key, values[key]]));
      await saveFormAction("/api/environment", { environment_id: values.environment_id, label: values.label, connection_name: values.connection_name, expected_identity, scope: values.scope }, "Expected target reference saved. No EBS connection or verification was performed.");
    }});
  }
  function taskForm(task) {
    const existing = !!task;
    const fields = [];
    if (!existing) fields.push({ name: "task_id", label: "Task ID", required: true, placeholder: "PO-SETUP-001" });
    fields.push({ name: "title", label: "Task title", required: true, value: task?.title || "", wide: existing });
    if (!existing) fields.push({ name: "module_id", label: "Module", type: "select", required: true, options: moduleOptions(), value: moduleOptions()[0]?.[0] || "" });
    fields.push({ name: "owner", label: "Responsible owner", value: workflowTask(task || {}).owner || task?.owner || "" }, { name: "dependencies", label: "Dependency task IDs", type: "csv", value: list(task?.dependencies).join(", "), help: "Comma-separated existing task IDs; plan validation detects gaps and cycles." });
    if (!existing) fields.push({ name: "execution_mode", label: "Task execution mode", type: "select", options: [["manual", "Manual"], ["assisted", "Assisted host workflow"]], value: "manual" });
    fields.push({ name: "records", label: "Structured setup records", type: "json", value: task?.records || [], wide: true, help: "Record inputs and source references. Existing workbook records retain their separate observation history." });
    if (!existing) fields.push({ name: "source_refs", label: "Source references", type: "json", value: [], wide: true, help: "Explicit source/evidence references for this task; an empty list does not prove source coverage." });
    openForm({ title: existing ? "Edit setup task" : "Add setup task", submitLabel: existing ? "Save task revision" : "Add task", intro: "Editing setup intent is a local project change. Dependent plans and approval bindings may become stale and require fresh review.", fields, onSubmit: async values => {
      await saveFormAction(existing ? `/api/tasks/${encodeURIComponent(task.task_id)}/update` : "/api/tasks", values, existing ? "Task revision saved." : "Setup task added.");
      if (existing) await openTask(task.task_id);
    }});
  }
  function statusForm(task) {
    const statuses = ["not_started", "ready", "in_progress", "blocked", "failed", "cancelled"];
    openForm({ title: "Update task workflow status", submitLabel: "Record status change", intro: "Workflow status is separate from live validation. Completion requires postvalidation; execution status comes from the controlled handoff and receipt workflow.", fields: [
      { name: "status", label: "Requested workflow status", type: "select", options: statuses.map(v => [v, human(v)]), value: statuses.includes(workflowTask(task).status) ? workflowTask(task).status : "in_progress", required: true },
      { name: "reason", label: "Reason for status change", type: "textarea", required: true, wide: true },
      { name: "evidence_refs", label: "Evidence references", type: "json", value: [], wide: true }
    ], onSubmit: async values => { await saveFormAction(`/api/tasks/${encodeURIComponent(task.task_id)}/status`, values, "Workflow status recorded."); await openTask(task.task_id); }});
  }
  function intakeForm() {
    const project = state.snapshot.project || {};
    openForm({ title: "Project intake and scope", submitLabel: "Record intake", fields: [
      { name: "objective", label: "Objective", type: "textarea", value: project.objective || "", required: true, wide: true },
      { name: "module_ids", label: "Modules", type: "modules", value: project.module_ids || [project.module_id].filter(Boolean), required: true, wide: true },
      { name: "scope", label: "Scope", type: "json", value: project.scope || {}, wide: true },
      { name: "requirements", label: "Requirements", type: "json", value: [], wide: true },
      { name: "assumptions", label: "Assumptions", type: "json", value: [], wide: true },
      { name: "source_refs", label: "Source references", type: "json", value: [], wide: true }
    ], onSubmit: values => saveFormAction("/api/intake", values, "Project intake artifact recorded.") });
  }
  function artifactForm() {
    const kinds = ["requirements", "baseline", "fit_gap", "blueprint", "test_plan", "handover"];
    openForm({ title: "Create project artifact", submitLabel: "Record artifact", intro: "Capture actual project content and provenance. This stores an artifact; it does not imply approval, execution or successful validation.", fields: [
      { name: "kind", label: "Artifact type", type: "select", options: kinds.map(v => [v, human(v)]), value: "requirements", required: true },
      { name: "content", label: "Artifact content", type: "json", value: {}, wide: true, required: true },
      { name: "source_refs", label: "Source references", type: "json", value: [], wide: true }
    ], onSubmit: values => saveFormAction("/api/artifacts", values, "Project artifact recorded.") });
  }
  function projectCompletionForm() {
    openForm({ title: "Review project completion", submitLabel: "Submit completion review", intro: "The backend requires completed/cancelled tasks, a current source-referenced handover artifact, no unresolved executions, and no active unused approvals. A reviewer declaration records consent, not authenticated identity.", fields: [
      { name: "reviewer", label: "Declared completion reviewer", required: true },
      { name: "handover_id", label: "Current handover artifact ID", required: true },
      { name: "reason", label: "Completion review and remaining boundaries", type: "textarea", required: true, wide: true }
    ], onSubmit: values => saveFormAction("/api/projects/complete", values, "Project completion review recorded.") });
  }
  function prevalidationForm() {
    openForm({ title: "Prevalidate implementation scope", submitLabel: "Record prevalidation choice", intro: "Run local completeness and dependency checks, or record an explicit scoped skip. A skip does not waive support, authorization, target identity or postvalidation gates.", fields: [
      { name: "choice", label: "Prevalidation choice", type: "select", options: [["run", "Run local prevalidation"], ["skip", "Record a scoped skip"]], value: "run", required: true },
      { name: "reason", label: "Scope / reason", type: "textarea", required: true, wide: true }
    ], onSubmit: async values => { const reply = await saveFormAction("/api/prevalidation", values, "Prevalidation choice recorded."); showArtifact(reply, "prevalidation"); } });
  }
  async function buildDependencyPlan() {
    try { const plan = await api("/api/plan", {}); await refresh(); showArtifact(plan, "dependency"); }
    catch (error) { toast(error.message); }
  }
  async function resumeProject() {
    try {
      const reply = await api("/api/resume");
      state.nextActions = list(reply.next_actions);
      showArtifact(reply, "resume");
    } catch (error) { toast(error.message); }
  }
  function approvalRequestForm(task) {
    const selected = task ? [task.task_id] : [];
    openForm({ title: "Request exact execution approval", submitLabel: "Create approval request", intro: "This creates an approval request only. For configure routes provide source_refs, one task_routes entry per task, and a private-project immutable script_ref/script_sha256 when script based. Manual routes require an actual checklist and evidence references. Missing support is a gap, not a synthetic writer.", fields: [
      { name: "task_ids", label: "Task IDs", type: "csv", value: selected.join(", "), required: true, help: "Comma-separated exact task IDs included in this approval." },
      { name: "operation", label: "Operation", type: "select", options: [["manual", "Manual task"], ["configure", "Configure through supported host route"]], value: task?.execution_mode === "assisted" ? "configure" : "manual", required: true },
      { name: "payload", label: "Exact execution payload", type: "json", value: { route: task?.execution_mode === "assisted" ? "sqlcl_supported_api" : "manual", source_refs: [], task_routes: [], checklist: [], evidence_refs: [] }, wide: true, required: true, rows: 12, help: "Routes: manual, sqlcl_supported_api, concurrent_request, fndload, open_interface. Complete real task-specific support and script evidence before requesting approval." },
      { name: "reason", label: "Reason and requested outcome", type: "textarea", required: true, wide: true }
    ], onSubmit: async values => { const reply = await saveFormAction("/api/approvals/request", values, "Execution approval requested. No EBS operation dispatched."); showArtifact(reply, "approval"); } });
  }
  function approvalDecisionForm(approval) {
    openForm({ title: "Review execution approval", kicker: "EXACT TARGET / PAYLOAD / BINDING", submitLabel: "Record declared decision", intro: "Review the entire target, task scope, payload, support evidence and binding below. The actor is a declared reviewer; this local consent record does not authenticate the owner or authorize any broader action.", context: approval, fields: [
      { name: "decision", label: "Decision", type: "select", options: [["", "Choose a decision"], ["approve", "Approve this exact binding"], ["reject", "Reject this request"]], value: "", required: true },
      { name: "actor", label: "Declared reviewer", required: true },
      { name: "reviewed_binding_sha256", label: "Retype the complete reviewed binding SHA-256", required: true, wide: true, pattern: "[a-fA-F0-9]{64}", help: "Copy or type only after reviewing the exact content. Changed scope requires a fresh request." },
      { name: "reason", label: "Decision reason", type: "textarea", wide: true, required: true }
    ], onSubmit: async values => { const reply = await saveFormAction(`/api/approvals/${encodeURIComponent(approval.approval_id)}/decide`, values, "Declared approval decision recorded."); showArtifact(reply, "approval"); } });
  }
  async function prepareExecution(approval) {
    const reply = await api("/api/executions/prepare", { approval_id: approval.approval_id });
    await refresh();
    showArtifact(reply, "execution");
    toast("One host handoff prepared. EBS has not been executed by this console.");
  }
  function executionReceiptForm(execution) {
    openForm({ title: "Record actual host execution receipt", submitLabel: "Record host receipt", intro: "Use actual host results only. A prepared packet is not execution evidence. Unknown dispatch blocks replay and requires reconciliation. A success receipt still requires task postvalidation.", context: execution.packet || execution, fields: [
      { name: "status", label: "Observed host outcome", type: "select", options: [["", "Choose the actual outcome"], ["submitted", "Request submitted; not complete"], ["running", "Request is running"], ["succeeded", "Host reported success"], ["failed", "Host reported failure"], ["unknown", "Dispatch or outcome unknown"]], value: "", required: true },
      { name: "dispatched_at", label: "Actual dispatch timestamp", required: true, placeholder: "ISO 8601 timestamp with timezone" },
      { name: "completed_at", label: "Actual completion timestamp", placeholder: "Required for succeeded / failed; ISO 8601 with timezone" },
      { name: "environment_identity", label: "Actual host-observed EBS identity", type: "json", value: {}, required: true, wide: true, help: "Actual db_name, instance_name, service_name, session_user, current_schema and ebs_release from the host receipt. Do not substitute the saved reference." },
      { name: "evidence_refs", label: "Actual evidence references", type: "json", value: [], required: true, wide: true },
      { name: "request_ids", label: "Returned EBS request identifiers", type: "json", value: [], wide: true, help: "Required for submitted/running asynchronous work. Use actual returned request identifiers." },
      { name: "message", label: "Outcome and remaining uncertainty", type: "textarea", required: true, wide: true }
    ], onSubmit: async values => { if (!values.completed_at) delete values.completed_at; const reply = await saveFormAction(`/api/executions/${encodeURIComponent(execution.execution_id)}/receipt`, values, "Actual host receipt recorded."); showArtifact(reply, "receipt"); } });
  }
  function postvalidationForm(task) {
    openForm({ title: "Postvalidate task completion", submitLabel: "Submit postvalidation evidence", intro: "Use an actual validation run or an evidence-backed manual review. The backend checks current bindings and completion gates. Manual review is not a database PASS.", fields: [
      { name: "kind", label: "Verification method", type: "select", options: [["validation_run", "Existing validation run"], ["manual_review", "Evidence-backed manual review"]], value: "validation_run", required: true },
      { name: "run_id", label: "Actual validation run ID", help: "Required for the validation-run method." },
      { name: "reviewer", label: "Declared manual reviewer", help: "Required for manual review; not authenticated identity." },
      { name: "checks", label: "Actual manual review checks", type: "json", value: [], wide: true, help: "Manual checks use name, status (pass/fail/unknown), and evidence_refs. Do not invent passing checks." },
      { name: "reason", label: "Review reasoning / remaining limits", type: "textarea", wide: true },
      { name: "evidence_refs", label: "Actual evidence references", type: "json", value: [], wide: true, required: true }
    ], onSubmit: async values => { if (!values.run_id) delete values.run_id; const reply = await saveFormAction(`/api/tasks/${encodeURIComponent(task.task_id)}/postvalidate`, values, "Postvalidation evidence recorded."); await openTask(task.task_id); return reply; } });
  }
  async function loadWorkspaceLists() {
    const results = await Promise.allSettled([api("/api/projects"), api("/api/modules")]);
    if (results[0].status === "fulfilled") state.projects = list(results[0].value.projects);
    if (results[1].status === "fulfilled") state.modules = list(results[1].value.modules);
    const select = $("projectSelector");
    select.replaceChildren();
    const choices = state.projects.length ? state.projects : [state.snapshot?.project].filter(Boolean);
    for (const project of choices) {
      const option = el("option", "", project.name || project.project_id);
      option.value = project.project_id;
      option.selected = project.project_id === state.projectId;
      select.append(option);
    }
    if (![...select.options].some(option => option.value === state.projectId)) {
      const option = el("option", "", state.projectId); option.value = state.projectId; option.selected = true; select.append(option);
    }
  }
  async function refresh() {
    if (state.refreshing) return;
    state.refreshing = true;
    $("refreshButton").disabled = true;
    $("refreshButton").setAttribute("aria-busy", "true");
    try {
      const snapshot = await api("/api/snapshot");
      if (!snapshot || typeof snapshot !== "object" || !Array.isArray(snapshot.tasks)) throw new Error("The local snapshot is missing its task catalog.");
      state.snapshot = snapshot;
      state.loadedAt = new Date().toISOString();
      await loadWorkspaceLists();
      notice("");
      renderConnection();
      renderView();
      $("prepareAllButton").disabled = !tasks().length;
      $("snapshotTime").textContent = `Snapshot loaded ${date(state.loadedAt)}`;
    } catch (error) {
      notice(`${error.message} ${state.snapshot ? "The previously loaded snapshot remains visible; it may be stale." : "No live environment state has been inferred."}`, "error");
      if (!state.snapshot) {
        const failure = el("section", "error-state");
        append(failure, el("h2", "", "Local workspace unavailable"), el("p", "", "The console could not load its project snapshot. Check that the local registry service is running, then retry."), button("Retry connection", "button secondary", refresh, "refresh"));
        $("viewContent").replaceChildren(failure);
        $("viewContent").setAttribute("aria-busy", "false");
      }
    } finally {
      state.refreshing = false;
      $("refreshButton").disabled = false;
      $("refreshButton").removeAttribute("aria-busy");
    }
  }
  function showDialog(dialog) { if (!dialog.open) dialog.showModal(); }
  async function openTask(taskId) {
    const request = ++state.taskRequest;
    state.selectedTask = null;
    state.activeTab = "summary";
    $("taskTitle").textContent = "Loading task details";
    $("taskKicker").textContent = "SETUP TASK";
    $("taskSubtitle").textContent = taskId;
    $("taskBody").replaceChildren(empty("Retrieving task records from the local service…"));
    $("taskPlanButton").disabled = true;
    $("taskValidateButton").disabled = true;
    $("taskApprovalButton").disabled = true;
    showDialog($("taskDialog"));
    try {
      const payload = await api(`/api/tasks/${encodeURIComponent(taskId)}`);
      const task = payload?.task || payload;
      if (!task || task.task_id !== taskId) throw new Error("The returned task does not match the requested task.");
      if (request !== state.taskRequest) return;
      state.selectedTask = task;
      $("taskPlanButton").disabled = false;
      const workbookReview = state.snapshot.project?.scope?.review_kind === "pc-v4-workbook-review";
      $("taskValidateButton").disabled = workbookReview || !task.capability?.read_only;
      $("taskApprovalButton").disabled = workbookReview;
      renderTask();
    } catch (error) {
      if (request !== state.taskRequest) return;
      $("taskTitle").textContent = "Task could not be loaded";
      $("taskBody").replaceChildren(note(error.message));
    }
  }
  function renderTask() {
    const task = state.selectedTask;
    if (!task) return;
    $("taskKicker").textContent = `${task.phase || "SETUP"} / ${task.task_id}`.toUpperCase();
    $("taskTitle").textContent = task.title || task.task_id;
    $("taskSubtitle").textContent = task.detail_tab ? `Workbook detail tab: ${task.detail_tab}` : "Recorded input and evidence review";
    for (const tab of $("detailTabs").querySelectorAll("button[data-tab]")) {
      const active = tab.dataset.tab === state.activeTab;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
    }
    const section = el("section");
    section.id = `panel-${state.activeTab}`;
    section.setAttribute("role", "tabpanel");
    section.setAttribute("aria-labelledby", `tab-${state.activeTab}`);
    section.tabIndex = 0;
    const builders = { summary: taskSummary, records: taskRecords, evidence: taskEvidence, decisions: taskDecisions, lifecycle: taskLifecycle };
    section.append(builders[state.activeTab](task));
    $("taskBody").replaceChildren(section);
  }
  function taskSummary(task) {
    const grid = el("div", "task-details-grid");
    const scope = el("section", "detail-card");
    append(scope, el("h3", "", "Recorded setup intent"), facts([["Workflow status", human(workflowTask(task).status || "not_started")], ["Responsible owner", workflowTask(task).owner || task.owner], ["Workbook / planned status", task.planned_status], ["Detail tab", task.detail_tab], ["Records", list(task.records).length], ["Support classification", badge(task.support_classification || "Unclassified")], ["API metadata", task.api_available]]));
    const obs = observation(task);
    const evidence = el("section", "detail-card");
    append(evidence, el("h3", "", "Live observation"), facts([["Observed status", badge(taskStatus(task))], ["Checked at", obs.checked_at ? date(obs.checked_at) : "Not checked"], ["Observation", obs.message || "No live evidence has been supplied."]]));
    const deps = el("section", "detail-card full-width");
    append(deps, el("h3", "", "Dependencies and blockers"));
    const dependencies = list(task.dependencies);
    if (dependencies.length) {
      const chips = el("div", "chip-list");
      dependencies.forEach(dep => chips.append(badge(typeof dep === "object" ? dep.task_id || dep.title || display(dep) : dep, "plum")));
      deps.append(chips);
    } else deps.append(el("p", "wide-note", "No task dependencies are recorded."));
    const blockers = list(task.blockers);
    if (blockers.length) {
      const ul = el("ul", "plain-list");
      blockers.forEach(blocker => ul.append(el("li", "", typeof blocker === "object" ? blocker.message || blocker.reason || display(blocker) : blocker)));
      deps.append(ul);
    } else deps.append(el("p", "record-note", "No explicit blockers are listed. This does not establish readiness or authorization to execute."));
    append(grid, scope, evidence, deps);
    if (task.operational_baseline) {
      const baseline = el("section", "detail-card full-width");
      append(baseline, el("h3", "", "V4 baseline and how to"), facts([
        ["Setup sequence", task.sequence],
        ["V4 API and route cells", task.operational_baseline.api_columns],
        ["Declared interfaces", list(task.api_routines).join(" · ")],
        ["V4 how-to notes", task.execution_route],
        ["Effective route", human(task.effective_route)],
        ["Installed skill routes", list(task.host_skill_routes).join(" · ")],
        ["BR100 design context", task.br100 ? `${task.br100.step_id} · ${task.br100.title}` : "V4 activity"],
        ["Mapping rationale", task.mapping_basis]
      ]));
      for (const item of list(task.review_notes)) baseline.append(el("p", "record-note", item.note));
      grid.append(baseline);
    }
    return grid;
  }
  function sourceText(source) {
    if (!source) return "No source reference";
    if (typeof source === "string") return source;
    if (typeof source === "object" && !Object.keys(source).length) return "No source reference";
    const pieces = [];
    if (source.sheet) pieces.push(`Sheet: ${source.sheet}`);
    if (source.row !== undefined && source.row !== null) pieces.push(`Row: ${source.row}`);
    if (source.value_cell) pieces.push(`Cell: ${source.value_cell}`);
    if (source.file || source.path) pieces.push(String(source.file || source.path));
    return pieces.length ? pieces.join(" · ") : display(source);
  }
  function assertionValue(check, key) {
    if (!Object.hasOwn(check, key) || check[key] === undefined) return "No evidence";
    if (check[key] === null) return "NULL / absent";
    if (check[key] === "") return "Empty text";
    return display(check[key]);
  }
  function taskRecords(task) {
    const root = el("div", "content-stack");
    root.append(note("These are recorded source values, not editable fields or a report of live database values. Blank and unresolved input states remain explicit."));
    if (!list(task.records).length) { root.append(empty("No record inputs were supplied for this task.")); return root; }
    for (const record of task.records) {
      const card = el("article", "record-card");
      const head = append(el("header"), el("h3", "", record.title || record.record_id || "Source record"), el("p", "", record.record_id || ""));
      const t = table(["Field", "Recorded / expected input", "Value state", "Applicability", "Source reference"], "record-table");
      for (const field of list(record.fields)) {
        const name = append(el("td"), el("strong", "", field.name || field.field_id || "Field"));
        const value = append(el("td", "word-break"), display(field.value));
        if (field.notes) value.append(el("div", "record-note", display(field.notes)));
        const source = append(el("td", "source-ref"), sourceText(field.source));
        if (field.evidence_note) source.append(el("div", "record-note", display(field.evidence_note)));
        append(t.body, append(el("tr"), name, value, append(el("td"), badge(field.value_state || "Not recorded")), el("td", "", display(field.applicability)), source));
      }
      append(card, head, list(record.fields).length ? t.wrap : empty("This record has no supplied field rows."));
      root.append(card);
    }
    return root;
  }
  function taskEvidence(task) {
    const root = el("div", "content-stack");
    const obs = observation(task);
    const status = append(el("div", "evidence-header"), badge(taskStatus(task)), el("h3", "", obs.checked_at ? date(obs.checked_at) : "No timestamped live observation"));
    append(root, status, el("p", "evidence-message", obs.message || "Prepare a task validation packet and use the host SQLcl workflow to collect evidence."));
    if (obs.evidence_trust) root.append(el("p", "record-note", `Evidence basis: ${human(obs.evidence_trust)}`));
    const gaps = list(obs.coverage_gaps);
    if (gaps.length) {
      const scope = el("section", "detail-card");
      scope.append(el("h3", "", "Unchecked task scope"));
      const items = el("ul", "plain-list");
      for (const gap of gaps) items.append(el("li", "", typeof gap === "object" ? gap.message || gap.reason || display(gap) : gap));
      append(scope, items, el("p", "record-note", "Passing assertions below do not validate the unchecked scope above."));
      root.append(scope);
    }
    const checks = list(obs.checks);
    if (checks.length) {
      const t = table(["Check / query", "Expected", "Observed", "Status", "Source"], "record-table");
      for (const check of checks) {
        const identity = append(el("td"), el("strong", "", check.label || check.name || check.column || "Check"), el("div", "task-code", check.query_id || check.check_id || "No query ID"));
        if (check.column) identity.append(el("div", "record-note", `Result column: ${check.column}`));
        const source = check.source && (typeof check.source !== "object" || Object.keys(check.source).length) ? sourceText(check.source) : "Task-level assertion";
        append(t.body, append(el("tr"), identity, el("td", "word-break", assertionValue(check, "expected")), el("td", "word-break", assertionValue(check, "observed")), append(el("td"), badge(check.status || "UNKNOWN")), el("td", "source-ref", source)));
      }
      root.append(el("p", "record-note", `${checks.length} recorded assertions · Expected and observed values are displayed separately.`));
      root.append(t.wrap);
    } else root.append(empty("No individual check results have been recorded. Expected values have not been treated as observed values."));
    return root;
  }
  function renderDecisionList(decisions) {
    if (!decisions.length) return empty("No local review decisions have been recorded.");
    const stack = el("div", "activity-list");
    for (const decision of decisions) {
      const main = append(el("div"), el("h3", "", decision.task_id || "Project decision"), badge(decision.decision || "Recorded", "blue"), el("p", "", decision.reason || "No reason recorded"), el("time", "", date(decision.created_at || decision.recorded_at || decision.timestamp)));
      append(stack, append(el("article", "activity"), append(el("span", "activity-icon"), icon("document")), main));
    }
    return stack;
  }
  function taskDecisions(task) {
    const root = el("div", "content-stack");
    root.append(note("Record a local review decision about this task. This register does not approve, execute or change configuration in EBS."));
    root.append(renderDecisionList(list(state.snapshot.decisions).filter(d => d.task_id === task.task_id)));
    const form = el("form", "decision-form");
    const select = el("select");
    select.name = "decision";
    select.required = true;
    for (const [value, label] of [["needs_review", "Needs review"], ["accepted", "Accepted for local review"], ["deferred", "Deferred"]]) {
      const option = el("option", "", label); option.value = value; select.append(option);
    }
    const reason = el("textarea");
    reason.name = "reason";
    reason.required = true;
    reason.maxLength = 4000;
    reason.placeholder = "Record the rationale, unresolved question, or next action.";
    const submit = button("Record local decision", "button primary");
    submit.type = "submit";
    append(form, append(el("label", "", "Decision"), select), append(el("label", "", "Reason"), reason), submit);
    form.addEventListener("submit", event => {
      event.preventDefault();
      if (!reason.value.trim()) { reason.setCustomValidity("Enter a reason for this local decision."); reason.reportValidity(); return; }
      reason.setCustomValidity("");
      busy(submit, async () => {
        await api("/api/decisions", { task_id: task.task_id, decision: select.value, reason: reason.value.trim() });
        await refresh();
        if (state.selectedTask?.task_id === task.task_id) renderTask();
        toast("Local decision recorded. No EBS change was made.");
      });
    });
    reason.addEventListener("input", () => reason.setCustomValidity(""));
    root.append(form);
    return root;
  }
  function taskLifecycle(task) {
    const root = el("div", "content-stack");
    const current = workflowTask(task);
    root.append(note("Task workflow is separate from workbook completion and database observations. Completion requires current postvalidation; unknown execution outcomes require reconciliation."));
    root.append(facts([["Workflow status", human(current.status || "not_started")], ["Owner", current.owner || task.owner], ["Execution mode", task.execution_mode || task.capability?.execution], ["Latest change reason", current.reason || current.last_reason], ["Postvalidation", current.postvalidation ? display(current.postvalidation) : "Not recorded"]]));
    if (state.snapshot.project?.scope?.review_kind !== "pc-v4-workbook-review") {
      root.append(append(el("div", "workspace-actions"), button("Edit task inputs", "button secondary", () => taskForm(task)), button("Change workflow status", "button secondary", () => statusForm(task)), button("Request execution approval", "button primary", () => approvalRequestForm(task)), button("Submit postvalidation", "button secondary", () => postvalidationForm(task))));
    }
    root.append(jsonDetails(current, "Inspect lifecycle revision, bindings and history"));
    return root;
  }
  async function prepare(taskIds) {
    if (!taskIds.length) { toast("No tasks are available for validation."); return; }
    const packet = await api("/api/validation/prepare", { task_ids: taskIds });
    showArtifact(packet, "packet");
    toast("SQLcl packet prepared. EBS was not queried.");
  }
  function showArtifact(artifact, kind) {
    state.artifact = artifact;
    state.artifactKind = kind;
    const artifactTitles = { packet: ["HOST SQLCL VALIDATION HANDOFF", "SQLcl validation packet"], plan: ["LOCAL CONFIGURATION PLAN", "Configuration plan"], dependency: ["PROJECT DEPENDENCY PLAN", "Task sequence and planning gaps"], prevalidation: ["LOCAL SCOPE CHECK", "Scope prevalidation"], approval: ["EXACT EXECUTION AUTHORIZATION", "Execution approval record"], execution: ["AUTHORIZED HOST HANDOFF", "Execution handoff packet"], receipt: ["ACTUAL HOST OUTCOME", "Execution receipt"], resume: ["DURABLE PROJECT WORKFLOW", "Resume and next actions"] };
    const [kicker, title] = artifactTitles[kind] || ["LOCAL PROJECT ARTIFACT", "Project artifact"];
    $("packetKicker").textContent = kicker;
    $("packetTitle").textContent = title;
    const summary = $("packetSummary");
    summary.replaceChildren();
    if (kind === "packet") {
      const queries = list(artifact.queries);
      const label = artifact.packet_id || "Prepared query packet";
      append(summary, append(el("div", "packet-summary"), el("strong", "mono", label), badge(artifact.state || "PENDING_AGENT", "blue"), badge(`${queries.length} queries`, "plum")), note("This is a local query packet, not a validation result. The host agent must prove the intended environment and run the read-only checks through authorized SQLcl access. Review its results before drawing conclusions."));
    } else {
      const descriptions = {
        plan: "This is a local configuration plan. Review gaps and support evidence before requesting an execution approval.",
        dependency: "Review the computed sequence, dependency cycles and unresolved gaps. A plan is not execution authorization.",
        prevalidation: "These are local scope checks or a recorded scoped skip. They do not query EBS or waive execution gates.",
        approval: "Review the exact target, task scope, payload and binding. A declared reviewer records consent metadata; it is not authenticated owner identity.",
        execution: "This packet has been issued for an authorized host. It has not been executed by the console. The host must verify the target, follow the exact reviewed route, preserve evidence and report the actual outcome.",
        receipt: "This is the recorded host outcome. A success receipt still requires postvalidation. Unknown dispatch must be reconciled before any retry.",
        resume: "These next actions come from durable project state. Follow unresolved gates; do not infer successful execution from task status or packet creation."
      };
      append(summary, note(descriptions[kind] || "This is a local project artifact. Its creation does not dispatch an EBS operation."));
      if (kind === "resume" && list(artifact.next_actions).length) {
        const ul = el("ul", "plain-list");
        for (const action of artifact.next_actions) ul.append(el("li", "", typeof action === "object" ? action.message || action.action || action.next_action || display(action) : action));
        summary.append(ul);
      }
    }
    $("packetJson").textContent = JSON.stringify(redact(artifact), null, 2);
    showDialog($("packetDialog"));
  }
  function downloadArtifact() {
    if (!state.artifact) return;
    const base = state.artifact.packet_id || state.artifact.execution_id || state.artifact.approval_id || state.artifact.plan_id || state.selectedTask?.task_id || state.artifactKind;
    const filename = `${String(base).replace(/[^a-zA-Z0-9._-]/g, "_")}.json`;
    const blob = new Blob([JSON.stringify(redact(state.artifact), null, 2) + "\n"], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = el("a");
    a.href = url;
    a.download = filename;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  $("refreshButton").addEventListener("click", refresh);
  $("createProjectButton").addEventListener("click", projectForm);
  $("projectSelector").addEventListener("change", async event => {
    if (state.refreshing) return;
    state.projectId = event.currentTarget.value;
    state.snapshot = null;
    state.selectedTask = null;
    $("connectionStrip").hidden = true;
    $("prepareAllButton").disabled = true;
    if ($("taskDialog").open) $("taskDialog").close();
    $("viewContent").replaceChildren(empty("Loading the selected implementation project…"));
    await refresh();
  });
  $("closeWorkspaceButton").addEventListener("click", () => $("workspaceDialog").close());
  $("cancelWorkspaceButton").addEventListener("click", () => $("workspaceDialog").close());
  $("workspaceForm").addEventListener("submit", event => {
    event.preventDefault();
    if (!state.formSubmit) return;
    busy($("submitWorkspaceButton"), () => state.formSubmit());
  });
  $("prepareAllButton").addEventListener("click", event => busy(event.currentTarget, () => prepare(tasks().map(task => task.task_id))));
  $("closeTaskButton").addEventListener("click", () => $("taskDialog").close());
  $("closePacketButton").addEventListener("click", () => $("packetDialog").close());
  $("taskDialog").addEventListener("close", () => { state.taskRequest += 1; });
  $("downloadPacketButton").addEventListener("click", downloadArtifact);
  $("taskValidateButton").addEventListener("click", event => busy(event.currentTarget, () => prepare(state.selectedTask ? [state.selectedTask.task_id] : [])));
  $("taskApprovalButton").addEventListener("click", () => { if (state.selectedTask) approvalRequestForm(state.selectedTask); });
  $("taskPlanButton").addEventListener("click", event => busy(event.currentTarget, async () => {
    if (!state.selectedTask) return;
    const plan = await api(`/api/tasks/${encodeURIComponent(state.selectedTask.task_id)}/plan`, {});
    showArtifact(plan, "plan");
  }));
  $("detailTabs").addEventListener("click", event => {
    const tab = event.target.closest("button[data-tab]");
    if (tab) { state.activeTab = tab.dataset.tab; renderTask(); }
  });
  $("detailTabs").addEventListener("keydown", event => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    const tabs = [...$("detailTabs").querySelectorAll("button[data-tab]")];
    const current = tabs.indexOf(document.activeElement);
    if (current < 0) return;
    event.preventDefault();
    const target = event.key === "Home" ? 0 : event.key === "End" ? tabs.length - 1 : (current + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
    state.activeTab = tabs[target].dataset.tab;
    renderTask();
    tabs[target].focus();
  });
  $("menuButton").addEventListener("click", () => {
    const isOpen = $("sidebar").classList.toggle("open");
    $("menuButton").setAttribute("aria-expanded", String(isOpen));
    if (isOpen) $("navigation").querySelector("a[aria-current]")?.focus();
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && $("sidebar").classList.contains("open")) {
      $("sidebar").classList.remove("open");
      $("menuButton").setAttribute("aria-expanded", "false");
      $("menuButton").focus();
    }
  });
  window.addEventListener("hashchange", setRoute);
  setRoute();
  refresh();
})();
