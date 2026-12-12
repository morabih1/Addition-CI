// Shows one mode of the calculator at a time, and holds what the modes share.

const modes = document.querySelectorAll(".mode");
const modeLinks = document.querySelectorAll("nav a");

function showMode() {
  // The address decides the mode, so #graph can be bookmarked and Back works.
  const wanted = location.hash.slice(1);
  const name = [...modes].some((mode) => mode.id === wanted) ? wanted : "calculate";
  for (const mode of modes) mode.hidden = mode.id !== name;
  for (const link of modeLinks) {
    if (link.hash === `#${name}`) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  scrollTo(0, 0);
}
addEventListener("hashchange", showMode);
showMode();

async function callApi(path, data) {
  // Send JSON to web.py. Return its answer, or throw an Error the user can read.
  let answer;
  try {
    const response = await fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    answer = await response.json();
  } catch {
    throw new Error("Cannot reach the server. Check your connection and try again.");
  }
  if (answer.error) throw new Error(`Error: ${answer.error}`);
  return answer;
}

function element(tag, text = "", className = "") {
  // Make an HTML element. textContent keeps typed text from running as HTML.
  const made = document.createElement(tag);
  made.textContent = text;
  if (className) made.className = className;
  return made;
}

function makeGrid(rows, columns, name, old = []) {
  // Make a grid of number boxes, and keep the numbers of the old grid.
  const grid = element("div", "", "grid");
  grid.style.setProperty("--columns", columns);
  for (let row = 0; row < rows; row++) {
    for (let column = 0; column < columns; column++) {
      const box = element("input");
      box.value = old[row]?.[column] ?? "";
      box.placeholder = "0";
      box.maxLength = 30;
      box.autocomplete = "off";
      box.setAttribute("aria-label", `${name}, row ${row + 1}, column ${column + 1}`);
      grid.append(box);
    }
  }
  return grid;
}

function readGrid(grid) {
  // Return the text of the boxes as a list of rows.
  const columns = Number(grid.style.getPropertyValue("--columns"));
  const texts = [...grid.children].map((box) => box.value);
  return Array.from({ length: texts.length / columns }, (_, row) => texts.slice(row * columns, (row + 1) * columns));
}

function bigNumber(name, value) {
  // Show a result such as det A = -2.
  const line = element("p", `${name} = `, "big");
  line.append(element("strong", value));
  return line;
}

async function showResult(box, task) {
  // Run a task that returns HTML elements, and show them or the error in the box.
  box.setAttribute("aria-busy", "true");
  try {
    box.replaceChildren(...await task());
  } catch (error) {
    box.replaceChildren(element("p", error.message, "error"));
  } finally {
    box.removeAttribute("aria-busy");
  }
}

// Make the website installable as an app. See sw.js.
navigator.serviceWorker?.register("/sw.js").catch(() => { /* the website works without it */ });
