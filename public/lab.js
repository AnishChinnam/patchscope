const $ = (id) => document.getElementById(id),
  live = location.hostname === "127.0.0.1" && location.port === "8761";
let mode = "repo",
  version = 0;
cases.forEach((r, i) => $("choose").add(new Option(r.name, i)));
$("choose").value = "6";
$("mode").textContent = live ? "Editable · never executed" : "Recorded example";
$("review").hidden = !live;
$("code").readOnly = !live;
function render(report) {
  $("notes").replaceChildren();
  function line(tag, text) {
    let el = document.createElement(tag);
    el.textContent = text;
    $("notes").append(el);
  }
  if (!report.findings.length) {
    line("h3", "No flags");
    line("p", "No configured check matched. A human review is still needed.");
  }
  for (let f of report.findings) {
    line("h3", f.rule);
    line("p", f.note);
    line(
      "small",
      "Line " +
        f.line +
        (f.priority == null
          ? ""
          : " · Model ranking score " + f.priority.toFixed(3)),
    );
  }
  $("timing").textContent =
    (report.model ? "Qwen + Python checks" : "Python checks") +
    " · " +
    report.elapsed_ms +
    " ms";
}
function reset() {
  version++;
  $("repo").setAttribute("aria-pressed", mode === "repo");
  $("diff").setAttribute("aria-pressed", mode === "diff");
  $("reference").style.visibility = mode === "repo" ? "visible" : "hidden";
  const sample = cases[$("choose").value];
  if (sample.code === $("code").value) {
    render(sample[mode]);
    $("timing").textContent += " · recorded";
  } else {
    $("notes").textContent = "Run the review to check your edits.";
    $("timing").textContent = "";
  }
}
$("code").oninput = reset;
$("choose").onchange = () => {
  $("code").value = cases[$("choose").value].code;
  reset();
};
for (let m of ["diff", "repo"])
  $(m).onclick = () => {
    mode = m;
    reset();
  };
$("review").onclick = async () => {
  const id = ++version;
  $("review").disabled = true;
  $("notes").textContent = "Reviewing locally…";
  $("timing").textContent = "";
  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code: $("code").value, context: mode === "repo" }),
    });
    const report = await res.json();
    if (id === version) render(report);
  } catch {
    if (id === version)
      $("notes").textContent =
        "Review unavailable. Check the local server or shorten your code.";
  } finally {
    $("review").disabled = false;
  }
};
$("choose").onchange();
for (let m of ["diff", "repo"]) {
  const count = (kind) =>
    cases.filter((r) => r.expected === kind && r[m].findings.length).length;
  $("bars").innerHTML +=
    `<div><b>${m === "repo" ? "With context" : "Diff only"}</b> · ${count(1)} of 8 issues found<div class="track">${Array.from({ length: 8 }, (_, i) => '<i class="' + (i < count(1) ? "hit" : "") + '"></i>').join("")}</div>${count(0)} of 8 clean cases flagged</div>`;
}
