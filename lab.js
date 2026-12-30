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
    if (f.suggestion)
      line(
        "p",
        "Suggested fix · " +
          f.suggestion
            .replace(/`{3}(python|javascript|typescript)?/g, "")
            .trim(),
      );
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
    (report.browser
      ? "Browser pattern checks"
      : report.model
        ? "Qwen + Python checks"
        : "Python checks") +
    " · " +
    report.elapsed_ms +
    " ms";
}
function reset() {
  version++;
  $("repo").setAttribute("aria-pressed", mode === "repo");
  $("diff").setAttribute("aria-pressed", mode === "diff");
  $("reference").style.visibility = mode === "repo" ? "visible" : "hidden";
  if ($("language").value !== "py") {
    $("notes").textContent =
      "Check async forEach calls and NaN comparisons. Code stays in this tab.";
    $("timing").textContent = "";
    return;
  }
  const sample = cases[$("choose").value];
  if (sample.code === $("code").value) {
    render(sample[mode]);
    $("timing").textContent += " · recorded";
  } else {
    $("notes").textContent = "Run the review to check your edits.";
    $("timing").textContent = "";
  }
}
const drafts = {
  js: "items.forEach(async item => {\n  await save(item)\n})",
  ts: "const value: number = Number(input)\nif (value === NaN) throw Error('Invalid')",
};
let language = "py";
$("assistant").hidden = !live;
$("language").onchange = () => {
  drafts[language] = $("code").value;
  language = $("language").value;
  const py = language === "py";
  $("code").value = drafts[language];
  $("file").textContent = "change." + language;
  $("code").setAttribute(
    "aria-label",
    $("language").selectedOptions[0].text + " change",
  );
  $("examples").hidden =
    $("reference").hidden =
    document.querySelector(".switch").hidden =
      !py;
  $("code").readOnly = $("review").hidden = py && !live;
  $("assistant").hidden = !py || !live;
  $("mode").textContent =
    py && !live ? "Recorded example" : "Editable · never executed";
  reset();
};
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
  if (language !== "py") {
    const start = performance.now(),
      findings = [];
    $("code")
      .value.split("\n")
      .forEach((s, i) => {
        if (/^\s*(?:\/\/|\*|\/\*)/.test(s)) return;
        if (/(?:===?|!==?)\s*NaN\b/.test(s))
          findings.push({
            rule: "NaN comparison",
            note: "Use Number.isNaN(value) to check for NaN.",
            line: i + 1,
          });
        if (/\.forEach\(\s*async\b/.test(s))
          findings.push({
            rule: "Unawaited work",
            note: "forEach ignores returned promises. Use for...of with await or await Promise.all.",
            line: i + 1,
          });
      });
    render({
      browser: true,
      findings,
      elapsed_ms: (performance.now() - start).toFixed(2),
    });
    return;
  }
  const id = ++version;
  $("review").disabled = true;
  $("notes").textContent = "Reviewing locally…";
  $("timing").textContent = "";
  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        code: $("code").value,
        context: mode === "repo",
        explain: $("explain").checked,
      }),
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
