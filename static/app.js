// The front end of the calculator: the keys, the keyboard, the memory, the theme
// and the history. Every expression is calculated by the Python API in web.py.
// The other modes have their own files.
const root = document.documentElement;
const calculator = document.querySelector(".calculator");
const input = calculator.querySelector("input");
const answerBox = calculator.querySelector(".answer");
const historyList = document.querySelector(".history ul");
const themeButton = document.querySelector(".theme");
const clearHistoryButton = document.querySelector(".clear");
const angleButtons = document.querySelectorAll(".angle");
const padButtons = calculator.querySelectorAll(".tabs button");
const memoryLabel = calculator.querySelector(".memory");

// True just after a result: the next number starts again, the next operator continues.
let finished = false;

// The latest calculations, newest first. They stay until this browser tab is closed.
const MAX_HISTORY = 20;
let history = [];
try { history = JSON.parse(sessionStorage.getItem("history")) || []; } catch { /* storage is blocked */ }

// On a phone, use our keys instead of the phone's keyboard.
if (matchMedia("(pointer: coarse)").matches) input.inputMode = "none";

function showTheme() {
  themeButton.textContent = root.dataset.theme === "dark" ? "Light mode" : "Dark mode";
}
themeButton.hidden = false;
themeButton.addEventListener("click", () => {
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  try { localStorage.setItem("theme", root.dataset.theme); } catch { /* storage is blocked */ }
  showTheme();
  document.dispatchEvent(new Event("themechange"));
});
showTheme();

function pretty(expression) {
  // Show the expression with mathematical symbols.
  const symbols = { "*": "\u00d7", "/": "\u00f7", "-": "\u2212", sqrt: "\u221a", cbrt: "\u221b", pi: "\u03c0" };
  return expression.replace(/sqrt|cbrt|pi|[-*/]/gi, (text) => symbols[text.toLowerCase()]);
}

// Angles: degrees or radians. Only sin, cos, tan and their inverses use the unit.
let angle = "deg";

function setAngle(unit) {
  angle = unit;
  document.dispatchEvent(new CustomEvent("anglechange", { detail: unit }));
  for (const button of angleButtons) button.setAttribute("aria-pressed", String(button.dataset.unit === unit));
}
for (const button of angleButtons) button.addEventListener("click", () => setAngle(button.dataset.unit));

function setPad(pad) {
  // Phones show one set of keys at a time.
  calculator.dataset.pad = pad;
  for (const button of padButtons) button.setAttribute("aria-pressed", String(button.dataset.pad === pad));
}
for (const button of padButtons) button.addEventListener("click", () => setPad(button.dataset.pad));

// Memory: MC clears it, MR types it, M+ and M- add or subtract the result.
let memory = null;

function setMemory(value) {
  memory = value;
  memoryLabel.hidden = value === null;
  memoryLabel.textContent = value === null ? "" : `M ${value}`;
}

async function changeMemory(sign) {
  if (!finished) await calculate(input.value.trim());
  if (!finished) return;
  const result = Number(answerBox.querySelector("strong").textContent);
  const total = String(Number(((memory ?? 0) + sign * result).toPrecision(14)));
  if (/[eIN]/.test(total)) showError("Error: This number does not fit in the memory");
  else setMemory(Number(total));
}

function showAnswer(expression, result) {
  // Long results get a smaller size so they fit on the screen.
  const line = document.createElement("p");
  const number = document.createElement("strong");
  number.textContent = result;
  number.style.fontSize = Math.max(1, Math.min(2.75, 34 / result.length)) + "rem";
  line.append(`${pretty(expression)} = `, number);
  answerBox.replaceChildren(line);
  finished = true;
}

function showError(text) {
  const line = document.createElement("p");
  line.className = "error";
  line.textContent = text;
  answerBox.replaceChildren(line);
  finished = false;
}

function showHistory() {
  // textContent (not innerHTML) keeps typed text from running as HTML.
  const items = history.map(({ expression, result, unit }, index) => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.index = index;
    button.textContent = `${pretty(expression)} = ${result}`;
    if (/(sin|cos|tan)(?!h)/i.test(expression)) {
      const tag = document.createElement("small");
      tag.textContent = unit;
      button.append(tag);
    }
    item.append(button);
    return item;
  });
  if (items.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty";
    empty.textContent = "No calculations yet.";
    items.push(empty);
  }
  historyList.replaceChildren(...items);
}

function saveHistory(latest) {
  history = latest.slice(0, MAX_HISTORY);
  try { sessionStorage.setItem("history", JSON.stringify(history)); } catch { /* storage is blocked */ }
  showHistory();
}

function startNext(text) {
  // Decide what stays in the box when something is typed after a result.
  if (finished) {
    const answer = answerBox.querySelector("strong").textContent;
    const continues = /^\s*[-+*/%^!]/.test(text) && !answer.includes("e");
    input.value = continues ? answer : "";
  }
  forgetAnswer();
}

function forgetAnswer() {
  // The old result no longer matches the expression being typed.
  answerBox.replaceChildren();
  finished = false;
}

function insert(text) {
  startNext(text);
  const start = input.selectionStart;
  const end = input.selectionEnd;
  // Add the missing multiplication: 2 then sin( becomes 2 * sin(
  const before = input.value.slice(0, start);
  const afterValue = /([\d.)!]|pi|\be)\s*$/.test(before);
  const afterNumber = /[\d.]$/.test(before);
  if ((/^[a-z(]/.test(text) && afterValue) || (/^[\d.]/.test(text) && afterValue && !afterNumber)) text = ` * ${text}`;
  if (input.value.length - (end - start) + text.length > input.maxLength) return;
  input.setRangeText(text, start, end, "end");
  input.scrollLeft = input.scrollWidth;
}

function clearScreen() {
  input.value = "";
  forgetAnswer();
}

function deleteLast() {
  forgetAnswer();
  const end = input.selectionEnd;
  let start = input.selectionStart;
  if (start === end) {
    // Remove a whole " + ", "sin(" or "pi" at once, otherwise one character.
    const piece = input.value.slice(0, start).match(/( [-+*/%^] |[a-z]+\(|pi|.)$/);
    if (!piece) return;
    start -= piece[0].length;
  }
  input.setRangeText("", start, end, "end");
}

async function calculate(expression) {
  // Send the expression to the Python API and show its answer.
  const unit = angle;
  if (!expression || calculator.classList.contains("busy")) return;
  calculator.classList.add("busy");
  try {
    const response = await fetch("/api/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expression, angle: unit }),
    });
    const answer = await response.json();
    if (answer.error) {
      showError(`Error: ${answer.error}`);
    } else {
      showAnswer(expression, answer.result);
      saveHistory([{ expression, result: answer.result, unit }, ...history]);
    }
  } catch {
    showError("Cannot reach the server. Check your connection and try again.");
  } finally {
    calculator.classList.remove("busy");
  }
}

calculator.addEventListener("submit", (event) => {
  event.preventDefault();
  calculate(input.value.trim());
});

clearHistoryButton.addEventListener("click", () => saveHistory([]));

calculator.querySelector(".pads").addEventListener("click", (event) => {
  const key = event.target.closest("button");
  if (!key) return;
  const actions = {
    clear: clearScreen,
    delete: deleteLast,
    "memory-clear": () => setMemory(null),
    "memory-recall": () => { if (memory !== null) insert(String(memory)); },
    "memory-add": () => changeMemory(1),
    "memory-subtract": () => changeMemory(-1),
  };
  if (key.dataset.insert) insert(key.dataset.insert);
  else actions[key.dataset.action]?.();
  // A function needs a number next, so phones go back to the number keys.
  if (key.dataset.insert?.endsWith("(")) setPad("numbers");
});

historyList.addEventListener("click", (event) => {
  const entry = event.target.closest("button");
  if (!entry) return;
  const { expression, unit } = history[entry.dataset.index];
  clearScreen();
  input.value = expression;
  setAngle(unit);
  input.focus();
});

// Keyboard: type anywhere in the Calculate mode, Enter calculates, Escape clears.
const keyNames = { Enter: ".equals", "=": ".equals", Escape: "[data-action=clear]", Backspace: "[data-action=delete]" };
document.addEventListener("keydown", (event) => {
  if (event.ctrlKey || event.metaKey || event.altKey || calculator.closest(".mode").hidden) return;
  const typing = event.target === input;
  if (!typing && event.target !== document.body && !/^[\d.()+*/%^!=-]$/.test(event.key)) return;

  const key = [...calculator.querySelectorAll(".keys button")].find((button) =>
    keyNames[event.key] ? button.matches(keyNames[event.key]) : button.dataset.insert?.trim() === event.key);
  if (key) {
    key.classList.add("pressed");
    setTimeout(() => key.classList.remove("pressed"), 110);
  }

  if (event.key === "Escape") clearScreen();
  else if (event.key === "=" || (event.key === "Enter" && !typing)) { event.preventDefault(); calculator.requestSubmit(); }
  else if (event.key.length === 1) input.focus();
});
input.addEventListener("beforeinput", (event) => {
  if (!finished || !event.data) return;
  event.preventDefault();
  insert(event.data);
});
input.addEventListener("input", forgetAnswer);

showHistory();
