// The front end of the calculator: the keys, the keyboard, the theme and the
// history list. Every calculation is done by the Python API in web.py.
const root = document.documentElement;
const calculator = document.querySelector(".calculator");
const input = calculator.querySelector("input");
const answerBox = calculator.querySelector(".answer");
const historyList = document.querySelector(".history ul");
const themeButton = document.querySelector(".theme");
const clearHistoryButton = document.querySelector(".clear");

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
});
showTheme();

function showAnswer(expression, result) {
  // Long results get a smaller size so they fit on the screen.
  const line = document.createElement("p");
  const number = document.createElement("strong");
  number.textContent = result;
  number.style.fontSize = Math.max(1, Math.min(2.75, 34 / result.length)) + "rem";
  line.append(`${expression} = `, number);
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
  const items = history.map(({ expression, result }) => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.expression = expression;
    button.textContent = `${expression} = ${result}`;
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
    const continues = /^\s*[-+*/%^]/.test(text) && !answer.includes("e");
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
    // Remove a whole " + " or "sqrt(" at once, otherwise one character.
    const piece = input.value.slice(0, start).match(/( [-+*/%^] |sqrt\(|.)$/);
    if (!piece) return;
    start -= piece[0].length;
  }
  input.setRangeText("", start, end, "end");
}

async function calculate(expression) {
  // Send the expression to the Python API and show its answer.
  if (!expression || calculator.classList.contains("busy")) return;
  calculator.classList.add("busy");
  try {
    const response = await fetch("/api/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ expression }),
    });
    const answer = await response.json();
    if (answer.error) {
      showError(`Error: ${answer.error}`);
    } else {
      showAnswer(expression, answer.result);
      saveHistory([{ expression, result: answer.result }, ...history]);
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

calculator.querySelector(".keys").addEventListener("click", (event) => {
  const key = event.target.closest("button");
  if (!key) return;
  if (key.dataset.insert) insert(key.dataset.insert);
  if (key.dataset.action === "clear") clearScreen();
  if (key.dataset.action === "delete") deleteLast();
});

historyList.addEventListener("click", (event) => {
  const entry = event.target.closest("button");
  if (!entry) return;
  clearScreen();
  input.value = entry.dataset.expression;
  input.focus();
});

// Keyboard: type anywhere, Enter calculates, Escape clears.
const keyNames = { Enter: ".equals", "=": ".equals", Escape: "[data-action=clear]", Backspace: "[data-action=delete]" };
document.addEventListener("keydown", (event) => {
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  const typing = event.target === input;
  if (!typing && event.target !== document.body && !/^[\d.()+*/%^=-]$/.test(event.key)) return;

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
