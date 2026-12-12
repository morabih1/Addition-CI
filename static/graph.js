// Draws the graph of a function, such as y = sin(x), on a canvas.
// The Python API in web.py calculates the points. This file only draws them.
(() => {
  const section = document.querySelector(".graph");
  const form = section.querySelector("form");
  const canvas = section.querySelector("canvas");
  const output = section.querySelector("output");
  const pen = canvas.getContext("2d");

  // A range that shows a few waves of sin(x) in each angle unit.
  const usualRange = { deg: [-360, 360], rad: [-10, 10] };
  let unit = "deg";
  let points = [];
  let view = null; // the part of the plane on the screen: { left, right, bottom, top }
  let latestRequest = 0;

  const toScreenX = (x) => ((x - view.left) / (view.right - view.left)) * canvas.clientWidth;
  const toScreenY = (y) => ((view.top - y) / (view.top - view.bottom)) * canvas.clientHeight;
  const tidy = (number) => String(Number(number.toPrecision(6)));

  function showMessage(text, isError = false) {
    output.textContent = text;
    output.classList.toggle("error", isError);
  }

  function heightOfView() {
    // Ignore the few extreme values near a break, such as tan(x) at 90 degrees.
    const values = points.map(([, y]) => y).filter((y) => y !== null).sort((a, b) => a - b);
    const low = values[Math.floor(values.length * 0.04)];
    const high = values[Math.ceil(values.length * 0.96) - 1];
    const margin = (high - low) * 0.15 || Math.abs(high) * 0.5 || 1;
    return { bottom: low - margin, top: high + margin };
  }

  function gridStep(length, lines) {
    // Choose a round distance between grid lines: 1, 2 or 5 times a power of 10.
    const rough = length / lines;
    const power = 10 ** Math.floor(Math.log10(rough));
    return [1, 2, 5, 10].map((size) => size * power).find((step) => step >= rough);
  }

  function drawGrid(colors) {
    const { clientWidth: width, clientHeight: height } = canvas;
    const between = (value, low, high) => Math.min(Math.max(value, low), high);
    pen.font = "12px Helvetica, Arial, sans-serif";
    pen.lineWidth = 1;

    const stepX = gridStep(view.right - view.left, width / 90);
    pen.textAlign = "center";
    pen.textBaseline = "top";
    for (let n = Math.ceil(view.left / stepX); n * stepX <= view.right; n++) {
      const x = toScreenX(n * stepX);
      pen.strokeStyle = n === 0 ? colors.axis : colors.grid;
      pen.beginPath(); pen.moveTo(x, 0); pen.lineTo(x, height); pen.stroke();
      pen.fillStyle = colors.text;
      if (n !== 0 && x > 20 && x < width - 20) pen.fillText(tidy(n * stepX), x, between(toScreenY(0) + 6, 6, height - 18));
    }

    const stepY = gridStep(view.top - view.bottom, height / 55);
    pen.textAlign = "left";
    pen.textBaseline = "middle";
    for (let n = Math.ceil(view.bottom / stepY); n * stepY <= view.top; n++) {
      const y = toScreenY(n * stepY);
      pen.strokeStyle = n === 0 ? colors.axis : colors.grid;
      pen.beginPath(); pen.moveTo(0, y); pen.lineTo(width, y); pen.stroke();
      pen.fillStyle = colors.text;
      if (n !== 0 && y > 12 && y < height - 12) pen.fillText(tidy(n * stepY), between(toScreenX(0) + 7, 7, width - 60), y - 8);
    }
  }

  function drawCurve(color) {
    const height = view.top - view.bottom;
    const limit = (y) => Math.min(Math.max(y, view.bottom - height), view.top + height);
    pen.strokeStyle = color;
    pen.lineWidth = 2.5;
    pen.lineJoin = "round";
    pen.beginPath();
    let previous = null;
    for (const [x, y] of points) {
      // Lift the pen where there is no value, and at a jump from one side to the other.
      const jump = previous !== null && y !== null && Math.abs(y - previous) > height && y * previous < 0;
      if (y !== null) {
        if (previous === null || jump) pen.moveTo(toScreenX(x), toScreenY(limit(y)));
        else pen.lineTo(toScreenX(x), toScreenY(limit(y)));
      }
      previous = y;
    }
    pen.stroke();
  }

  function draw(marked = null) {
    // Use every pixel of sharp screens, then draw in normal CSS sizes.
    const scale = window.devicePixelRatio || 1;
    canvas.width = canvas.clientWidth * scale;
    canvas.height = canvas.clientHeight * scale;
    pen.scale(scale, scale);
    if (!view) return;

    const style = getComputedStyle(document.documentElement);
    const color = (name) => style.getPropertyValue(name).trim();
    drawGrid({ grid: color("--line"), axis: color("--muted"), text: color("--muted") });
    drawCurve(color("--curve"));
    if (marked) {
      pen.fillStyle = color("--ink");
      pen.beginPath();
      pen.arc(toScreenX(marked[0]), toScreenY(marked[1]), 5, 0, 2 * Math.PI);
      pen.fill();
    }
  }

  async function plot() {
    const request = ++latestRequest;
    const expression = form.elements.expression.value.trim();
    const start = Number(form.elements.start.value);
    const end = Number(form.elements.end.value);
    try {
      const response = await fetch("/api/graph", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ expression, start, end, angle: unit }),
      });
      const answer = await response.json();
      if (request !== latestRequest) return; // a newer graph was asked for
      if (answer.error) return showMessage(`Error: ${answer.error}`, true);
      if (answer.points.every(([, y]) => y === null)) return showMessage("Error: This function has no values in this range", true);
      points = answer.points;
      view = { left: start, right: end, ...heightOfView() };
      canvas.setAttribute("aria-label", `Graph of y = ${expression} for x from ${start} to ${end}`);
      showMessage("");
      draw();
    } catch {
      if (request === latestRequest) showMessage("Cannot reach the server. Check your connection and try again.", true);
    }
  }

  function setRange(start, end) {
    form.elements.start.value = tidy(start);
    form.elements.end.value = tidy(end);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    plot();
  });

  for (const button of form.querySelectorAll("[data-zoom]")) {
    button.addEventListener("click", () => {
      const start = Number(form.elements.start.value);
      const end = Number(form.elements.end.value);
      const middle = (start + end) / 2;
      const half = ((end - start) / 2) * Number(button.dataset.zoom);
      setRange(middle - half, middle + half);
      plot();
    });
  }

  // Show the nearest point under the mouse or finger.
  canvas.addEventListener("pointermove", (event) => {
    if (!view || output.classList.contains("error")) return;
    const part = event.offsetX / canvas.clientWidth;
    const point = points[Math.min(Math.max(Math.round(part * (points.length - 1)), 0), points.length - 1)];
    if (point[1] === null) {
      showMessage(`x = ${tidy(point[0])}, no value`);
      draw();
    } else {
      showMessage(`x = ${tidy(point[0])}, y = ${tidy(point[1])}`);
      draw(point);
    }
  });
  canvas.addEventListener("pointerleave", () => {
    if (output.classList.contains("error")) return;
    showMessage("");
    draw();
  });

  document.addEventListener("anglechange", (event) => {
    if (event.detail === unit) return;
    unit = event.detail;
    setRange(...usualRange[unit]);
    plot();
  });
  document.addEventListener("themechange", () => draw());
  new ResizeObserver(() => draw()).observe(canvas.parentElement);

  setRange(...usualRange[unit]);
  plot();
})();
