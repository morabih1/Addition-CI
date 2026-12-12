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
