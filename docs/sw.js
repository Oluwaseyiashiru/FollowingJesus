// Keeps the site on the phone. Newest page first; the saved one when there is no internet or it is slow.
importScripts("files.js"); // written by tools/build.py: FILES, and a mark that changes when any of them does
const NAME = "following-jesus"; // github.io is shared with other sites, so the name must be ours
const save = async (req, res) => (await caches.open(NAME)).put(req, res);

self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(NAME).then((c) => c.addAll(FILES.map((f) => new Request(f, { cache: "no-cache" })))));
});
self.addEventListener("activate", (e) => e.waitUntil(clients.claim()));

self.addEventListener("fetch", (e) => {
  const { request: req } = e;
  if (req.method !== "GET" || !req.url.startsWith(registration.scope)) return;
  const net = fetch(req).then((res) => {
    if (res.status === 200) e.waitUntil(save(req, res.clone()).catch(() => {})); // a full phone must not stop the page
    return res;
  });
  e.respondWith((async () => {
    const old = await caches.match(req, { cacheName: NAME, ignoreSearch: true });
    if (old) return Promise.race([net.catch(() => old), new Promise((done) => setTimeout(done, 3000, old))]);
    return net.catch(async () => (req.mode === "navigate" && await caches.match("offline.html", { cacheName: NAME })) || Response.error());
  })());
  e.waitUntil(net.catch(() => {}));
});
