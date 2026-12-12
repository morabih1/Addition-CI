// Table mode: the values of f(x) and g(x) from start to end.
(() => {
  const form = document.querySelector("#table form");
  const box = document.querySelector("#table .result");

  function makeTable(rows) {
    const table = element("table");
    const head = table.createTHead().insertRow();
    for (const name of ["x", "f(x)", "g(x)"].slice(0, rows[0].length)) {
      const cell = element("th", name);
      cell.scope = "col";
      head.append(cell);
    }
    const body = table.createTBody();
    for (const row of rows) {
      const line = body.insertRow();
      for (const value of row) line.append(element("td", value ?? "no value", value === null ? "missing" : ""));
    }
    return table;
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const { f, g, start, end, step } = form.elements;
    showResult(box, async () => {
      const answer = await callApi("/api/table", {
        f: f.value, g: g.value, angle,
        start: start.valueAsNumber, end: end.valueAsNumber, step: step.valueAsNumber,
      });
      return [makeTable(answer.rows)];
    });
  });
})();
