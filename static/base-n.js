// Keep all digits as strings, even for integers beyond JavaScript's safe range.
(() => {
  const section = document.querySelector("#base-n");
  const form = section.querySelector("form");
  const output = section.querySelector(".result");
  let revision = 0;

  form.addEventListener("input", () => {
    revision++;
    output.replaceChildren();
    output.removeAttribute("aria-busy");
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const request = ++revision;
    output.setAttribute("aria-busy", "true");
    try {
      const values = await callApi("/api/base-n", Object.fromEntries(new FormData(form)));
      if (request === revision) {
        output.replaceChildren(bigNumber("Binary", values.binary), bigNumber("Decimal", values.decimal),
          bigNumber("Hexadecimal", values.hex));
      }
    } catch (error) {
      if (request === revision) output.replaceChildren(element("p", error.message, "error"));
    } finally {
      if (request === revision) output.removeAttribute("aria-busy");
    }
  });
})();
