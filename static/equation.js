// Equation mode: quadratic and cubic equations, and systems with 2 to 4 unknowns.
(() => {
  const section = document.querySelector("#equation");
  const form = section.querySelector("form");
  const choice = section.querySelector("select");
  const holder = section.querySelector(".equations");
  const box = section.querySelector(".result");

  // What to write after each box, and an example to start with.
  const kinds = {
    quadratic: { after: ["x\u00b2 +", "x +", "= 0"], example: [["1", "-5", "6"]] },
    cubic: { after: ["x\u00b3 +", "x\u00b2 +", "x +", "= 0"], example: [["1", "-6", "11", "-6"]] },
    system2: { after: ["x +", "y =", ""], example: [["2", "1", "5"], ["1", "-1", "1"]] },
    system3: { after: ["x +", "y +", "z =", ""], example: [["1", "1", "1", "6"], ["0", "2", "5", "-4"], ["2", "5", "-1", "27"]] },
    system4: { after: ["x +", "y +", "z +", "t =", ""], example: [["1", "1", "1", "1", "10"], ["1", "-1", "0", "0", "-1"], ["0", "1", "-1", "0", "-1"], ["0", "0", "1", "-1", "-1"]] },
  };

  function showBoxes() {
    const { after, example } = kinds[choice.value];
    holder.replaceChildren(...example.map((numbers, row) => {
      const line = element("div", "", "equation");
      numbers.forEach((number, column) => {
        const cell = element("input");
        cell.value = number;
        cell.placeholder = "0";
        cell.maxLength = 30;
        cell.autocomplete = "off";
        cell.setAttribute("aria-label", `Equation ${row + 1}, number ${column + 1}`);
        line.append(cell, element("span", after[column]));
      });
      return line;
    }));
    box.replaceChildren();
  }
  choice.addEventListener("change", showBoxes);

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const a = [...holder.children].map((line) => [...line.querySelectorAll("input")].map((cell) => cell.value));
    const type = choice.value.startsWith("system") ? "system" : "polynomial";
    showResult(box, async () => {
      const { solutions, steps } = await callApi("/api/equation", { type, a });
      return [...solutions.map(([name, value]) => bigNumber(name, value)), ...makeSteps(steps)];
    });
  });

  showBoxes();
})();
