// Matrix mode: two matrices up to 4 x 4, and the operations on them.
(() => {
  const section = document.querySelector("#matrix");
  const box = section.querySelector(".result");
  const grids = {};
  let latest = null; // the last matrix result, for "Use as A"

  function resize(name, values) {
    // Draw the boxes of matrix A or B again, with the chosen size.
    const holder = section.querySelector(`[data-matrix="${name}"]`);
    const [rows, columns] = [...holder.querySelectorAll("select")].map((select) => Number(select.value));
    const grid = makeGrid(rows, columns, `Matrix ${name}`, values ?? readGrid(grids[name]));
    if (grids[name]) grids[name].replaceWith(grid);
    else holder.append(grid);
    grids[name] = grid;
  }

  function useAsA() {
    const [rows, columns] = section.querySelectorAll('[data-matrix="A"] select');
    rows.value = latest.length;
    columns.value = latest[0].length;
    resize("A", latest);
  }

  function show(title, answer) {
    if (answer.number !== undefined) return [bigNumber(title, answer.number)];
    latest = answer.matrix;
    const table = element("table", "", "matrix");
    for (const row of latest) {
      const line = table.insertRow();
      for (const value of row) line.append(element("td", value));
    }
    const again = element("button", "Use as A", "second");
    again.type = "button";
    again.addEventListener("click", useAsA);
    return [element("p", `${title} =`, "big"), table, again];
  }

  for (const select of section.querySelectorAll("select")) {
    select.addEventListener("change", () => resize(select.closest("[data-matrix]").dataset.matrix));
  }

  section.querySelector(".operations").addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    const request = { operation: button.dataset.operation, a: readGrid(grids.A), b: readGrid(grids.B) };
    showResult(box, async () => show(button.textContent, await callApi("/api/matrix", request)));
  });

  resize("A", [["1", "2"], ["3", "4"]]);
  resize("B", [["5", "6"], ["7", "8"]]);
})();
