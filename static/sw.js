// Service worker: lets a phone or a computer install the website as an app.
// It keeps a copy of the pages, so the app opens without a connection.
// Calculations still need the server, because Python does them.

const CACHE = "calculator";

self.addEventListener("fetch", (event) => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== location.origin) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      // Use the newest files when there is a connection, and save them.
      const response = await fetch(request);
      if (response.ok) await cache.put(request, response.clone());
      return response;
    } catch {
      return (await cache.match(request)) || Response.error();
    }
  })());
});

self.addEventListener("install", (event) => {
  // Save the files that the first page needs.
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    const page = await (await fetch("/")).text();
    const files = [...page.matchAll(/(?:src|href)="(\/[\w.-]+)"/g)].map((found) => found[1]);
    await cache.addAll(["/", ...files]);
  })());
});
