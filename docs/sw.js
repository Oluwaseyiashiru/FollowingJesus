// Keeps the site on the phone. Newest page first; the saved one when there is no internet or it is slow.
importScripts("files.js"); // written by tools/build.py: FILES, and a mark that changes when any of them does
const NAME = "following-jesus"; // github.io is shared with other sites, so the name must be ours
const save = async (req, res) => (await caches.open(NAME)).put(req, res);

// Six at a time. A file that fails is left for the next page you open, so a weak line still gets there.
let filling;
async function fill(all) {
  const c = await caches.open(NAME), left = [...FILES];
  await Promise.all(Array.from({ length: 6 }, async () => {
    for (let f; (f = left.shift());) if (all || !await c.match(f)) await c.add(new Request(f, { cache: "no-cache" })).catch(() => {});
  }));
}
self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil(fill(true));
});
self.addEventListener("activate", (e) => e.waitUntil(clients.claim()));

self.addEventListener("fetch", (e) => {
  const { request: req } = e;
  if (req.method !== "GET" || !req.url.startsWith(registration.scope)) return;
  const get = () => fetch(req).then((res) => {
    if (res.status === 200) e.waitUntil(save(req, res.clone()).catch(() => {})); // a full phone must not stop the page
    return res;
  });
  if (req.url.includes("/locked/")) return e.respondWith(caches.match(req, { cacheName: NAME }).then((old) => old || get())); // named by content, so a saved one is never out of date
  const net = get();
  e.respondWith((async () => {
    const old = await caches.match(req, { cacheName: NAME, ignoreSearch: true });
    if (old) return Promise.race([net.catch(() => old), new Promise((done) => setTimeout(done, 3000, old))]);
    return net.catch(async () => (req.mode === "navigate" && await caches.match("offline.html", { cacheName: NAME })) || Response.error());
  })());
  e.waitUntil(net.catch(() => {}));
  if (req.mode === "navigate") e.waitUntil(filling ??= fill().finally(() => { filling = null; }));
});
