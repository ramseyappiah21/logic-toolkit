/* Logic Toolkit web client */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

async function api(path, body) {
  const opts = body
    ? {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }
    : { method: "GET" };
  const res = await fetch(path, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = data.detail || data.message || res.statusText;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return data;
}

function toast(msg) {
  const el = $("#toast");
  el.hidden = false;
  el.textContent = msg;
  clearTimeout(toast._t);
  toast._t = setTimeout(() => {
    el.hidden = true;
  }, 2800);
}

function setOut(el, html) {
  el.innerHTML = html;
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function boolCell(v) {
  return v ? "T" : "F";
}

function renderTable(variables, rows, formulaLabel) {
  const headers = [...variables, formulaLabel || "Result"];
  const head = headers.map((h) => `<th>${escapeHtml(h)}</th>`).join("");
  const body = rows
    .map((row) => {
      const cells = variables.map((v) => `<td>${boolCell(row[v])}</td>`).join("");
      return `<tr>${cells}<td>${boolCell(row.result)}</td></tr>`;
    })
    .join("");
  return `<div class="table-wrap"><table><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table></div>`;
}

function navigate(page) {
  $$(".page").forEach((p) => p.classList.remove("active"));
  $$(".nav-item").forEach((n) => n.classList.toggle("active", n.dataset.page === page));
  const target = $(`#page-${page}`);
  if (target) target.classList.add("active");
  $("#sidebar")?.classList.remove("open");
  if (page === "history") loadHistory();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function wireNav() {
  $$(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => navigate(btn.dataset.page));
  });
  $$("[data-go]").forEach((btn) => {
    btn.addEventListener("click", () => navigate(btn.dataset.go));
  });
  $("#menuToggle")?.addEventListener("click", () => {
    $("#sidebar").classList.toggle("open");
  });
}

function withLoading(btn, fn) {
  return async () => {
    const prev = btn.textContent;
    btn.disabled = true;
    btn.classList.add("loading");
    try {
      await fn();
    } catch (err) {
      toast(err.message || String(err));
    } finally {
      btn.disabled = false;
      btn.classList.remove("loading");
      btn.textContent = prev;
    }
  };
}

function wireTruth() {
  $("#truth-run").addEventListener(
    "click",
    withLoading($("#truth-run"), async () => {
      const formula = $("#truth-formula").value.trim();
      const res = await api("/api/truth-table", { formula });
      const d = res.data;
      const cls = d.classification.toUpperCase();
      const badge =
        cls === "TAUTOLOGY" ? "ok" : cls === "CONTRADICTION" ? "bad" : "warn";
      setOut(
        $("#truth-out"),
        `<span class="badge ${badge}">${escapeHtml(cls)}</span>
         ${renderTable(d.variables, d.rows, d.formula)}
         <pre class="explain">${escapeHtml(d.explanation)}</pre>`
      );
    })
  );
}

function wireEquiv() {
  $("#equiv-run").addEventListener(
    "click",
    withLoading($("#equiv-run"), async () => {
      const res = await api("/api/equivalence", {
        formula_a: $("#equiv-a").value.trim(),
        formula_b: $("#equiv-b").value.trim(),
      });
      const d = res.data;
      const badge = d.equivalent ? "ok" : "bad";
      const label = d.equivalent ? "EQUIVALENT" : "NOT EQUIVALENT";
      setOut(
        $("#equiv-out"),
        `<span class="badge ${badge}">${label}</span>
         <pre class="explain">${escapeHtml(d.explanation)}</pre>`
      );
    })
  );
}

function wireCnf() {
  $("#cnf-run").addEventListener(
    "click",
    withLoading($("#cnf-run"), async () => {
      const res = await api("/api/cnf", {
        formula: $("#cnf-formula").value.trim(),
      });
      const d = res.data;
      const steps = d.steps
        .map(
          (s, i) =>
            `<li><strong>${i + 1}. ${escapeHtml(s.description)}</strong>
             <small>${escapeHtml(s.before)} → ${escapeHtml(s.after)}</small></li>`
        )
        .join("");
      setOut(
        $("#cnf-out"),
        `<p><strong>CNF:</strong> <code>${escapeHtml(d.cnf)}</code></p>
         <p><strong>DNF:</strong> <code>${escapeHtml(d.dnf)}</code></p>
         <ul class="steps">${steps}</ul>
         <pre class="explain">${escapeHtml(d.explanation)}</pre>`
      );
    })
  );
}

function wireResolution() {
  $("#res-run").addEventListener(
    "click",
    withLoading($("#res-run"), async () => {
      const premises = $("#res-premises").value
        .split(/\r?\n/)
        .map((s) => s.trim())
        .filter(Boolean);
      const res = await api("/api/resolution", {
        premises,
        conclusion: $("#res-conclusion").value.trim(),
      });
      const d = res.data;
      const badge = d.valid ? "ok" : "bad";
      setOut(
        $("#res-out"),
        `<span class="badge ${badge}">${escapeHtml(d.status)}</span>
         <pre class="mono-block">${escapeHtml(d.proof_tree)}</pre>
         <pre class="explain">${escapeHtml(d.explanation)}</pre>`
      );
    })
  );
}

function wireSat() {
  $("#sat-run").addEventListener(
    "click",
    withLoading($("#sat-run"), async () => {
      const res = await api("/api/sat", {
        formula: $("#sat-formula").value.trim(),
        engine: $("#sat-engine").value,
      });
      const d = res.data;
      const badge = d.satisfiable ? "ok" : "bad";
      const assign = Object.entries(d.assignment || {})
        .map(([k, v]) => `${k} = ${v}`)
        .join("\n");
      setOut(
        $("#sat-out"),
        `<span class="badge ${badge}">${escapeHtml(d.status)} · ${escapeHtml(d.engine)}</span>
         <pre class="explain">${escapeHtml(d.explanation)}</pre>
         ${assign ? `<pre class="mono-block">${escapeHtml(assign)}</pre>` : ""}
         <pre class="mono-block">${escapeHtml((d.steps || []).join("\n"))}</pre>`
      );
    })
  );
}

function wirePredicate() {
  $("#pred-run").addEventListener(
    "click",
    withLoading($("#pred-run"), async () => {
      const res = await api("/api/predicate", {
        english: $("#pred-english").value.trim(),
      });
      const d = res.data;
      $("#pred-formula").value = d.formula;
      $("#pred-confirm").disabled = !d.formula;
      const notes = (d.notes || []).map((n) => `• ${escapeHtml(n)}`).join("\n");
      setOut(
        $("#pred-out"),
        `<pre class="explain">${escapeHtml(d.explanation)}\n\n${notes}</pre>`
      );
    })
  );
  $("#pred-confirm").addEventListener(
    "click",
    withLoading($("#pred-confirm"), async () => {
      const res = await api("/api/predicate/confirm", {
        english: $("#pred-english").value.trim(),
        formula: $("#pred-formula").value.trim(),
      });
      setOut($("#pred-out"), `<pre class="explain">${escapeHtml(res.message)}</pre>`);
      toast("Translation saved to history");
      $("#pred-confirm").disabled = true;
    })
  );
}

function wireProof() {
  $("#proof-run").addEventListener(
    "click",
    withLoading($("#proof-run"), async () => {
      const premises = $("#proof-premises").value
        .split(/\r?\n/)
        .map((s) => s.trim())
        .filter(Boolean);
      const res = await api("/api/proof", {
        premises,
        conclusion: $("#proof-goal").value.trim(),
        method: $("#proof-method").value,
      });
      const d = res.data;
      const badge = d.success ? "ok" : "warn";
      const steps = (d.steps || [])
        .map(
          (s) =>
            `<li><strong>${s.index}. ${escapeHtml(s.statement)}</strong>
             <small>${escapeHtml(s.justification)}</small></li>`
        )
        .join("");
      setOut(
        $("#proof-out"),
        `<span class="badge ${badge}">${d.success ? "SUCCEEDED" : "INCOMPLETE"}</span>
         <ul class="steps">${steps}</ul>
         <pre class="mono-block">${escapeHtml(d.proof_tree || "")}</pre>`
      );
    })
  );
}

async function loadHistory() {
  const q = $("#hist-q").value.trim();
  const url = q ? `/api/history?q=${encodeURIComponent(q)}` : "/api/history";
  try {
    const res = await api(url);
    const items = (res.data || [])
      .map(
        (e) => `<article class="hist-item">
          <time>${escapeHtml(e.created_at)}</time>
          <strong>${escapeHtml(e.module)}</strong>
          <div><code>${escapeHtml(e.input_text.slice(0, 120))}</code></div>
          <pre class="explain" style="margin-top:0.5rem">${escapeHtml(
            (e.output_text || "").slice(0, 400)
          )}</pre>
        </article>`
      )
      .join("");
    setOut(
      $("#hist-out"),
      items || `<p class="page-sub">No history yet. Run a module to save results.</p>`
    );
  } catch (err) {
    toast(err.message);
  }
}

function wireHistory() {
  $("#hist-search").addEventListener("click", loadHistory);
  $("#hist-q").addEventListener("keydown", (e) => {
    if (e.key === "Enter") loadHistory();
  });
  $("#hist-clear").addEventListener("click", async () => {
    if (!confirm("Clear all history?")) return;
    await fetch("/api/history", { method: "DELETE" });
    loadHistory();
    toast("History cleared");
  });
}

document.addEventListener("DOMContentLoaded", () => {
  wireNav();
  wireTruth();
  wireEquiv();
  wireCnf();
  wireResolution();
  wireSat();
  wirePredicate();
  wireProof();
  wireHistory();
});
