// The Priest Archive. Everything is decrypted here in the browser, and only with the right code.
// It comes in pieces: the first page at once, then the piece a page needs, and the rest quietly for reading without internet.
const gate = document.querySelector("#gate"), room = document.querySelector("#room"), said = document.querySelector("#said");
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const pages = {}, got = [];
let all, key, now, box;

async function get(url, options) {
  const r = await fetch(url, options);
  if (!r.ok) throw new Error("load");
  return r;
}
const lead = () => box ??= get("archive.json", { cache: "no-cache" }).then((r) => r.json()).catch((e) => { box = null; throw e; });
lead().catch(() => {}); // it comes while the code is typed

async function unlock(iv, data) {
  const open = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, key, data);
  return new Response(new Blob([open]).stream().pipeThrough(new DecompressionStream("gzip"))).json();
}

const load = (n) => got[n] ??= (async () => {
  const b = await (await get(`locked/${all.parts[n]}`)).arrayBuffer(), piece = await unlock(b.slice(0, 12), b.slice(12));
  Object.assign(pages, piece.pages);
  for (const k of ["R", "V", "W"]) Object.assign(D[k], piece[k]); // study.js reads the verses and words from here
  got[n].done = true;
})().catch((e) => { got[n] = null; throw e; });

// What a verse or word waits for, or nothing when it is already here
function need(it) {
  const books = "w" in it ? [it.w[0]] : D.R[it.r].k.map((k) => k.split(".")[0]);
  const left = [...new Set(books)].map((b) => all.books[b]).filter((n) => n !== undefined && !got[n]?.done);
  return left.length ? Promise.all(left.map(load)) : undefined;
}

async function rest() {
  const left = all.parts.map((_, n) => n);
  await Promise.all([1, 2, 3].map(async () => { while (left.length) await load(left.shift()).catch(() => {}); }));
  const saved = await caches.open("following-jesus"); // the name in sw.js
  for (const r of await saved.keys()) if (r.url.includes("/locked/") && !all.parts.some((p) => r.url.endsWith(p))) await saved.delete(r); // pieces of an older archive
}

const here = () => decodeURIComponent(location.hash.slice(1)) || "home";
async function show() {
  if (!all) return;
  const id = here(), n = all.where[id];
  if (n === undefined && id !== "home" && now) return; // a section of the page that is open, and the browser scrolls to it
  if (n !== undefined && !pages[id]) {
    room.innerHTML = '<div class="dusk"><h1>Opening…</h1></div>';
    scrollTo({ top: 0, behavior: "instant" });
    try {
      await load(n);
    } catch {
      if (here() !== id) return;
      room.innerHTML = '<div class="dusk"><h1>This page could not be loaded</h1><p class="lead">Check your connection and try again.</p><p><button type="button" class="go">Try again</button></p></div>';
      room.querySelector("button").onclick = show;
      return;
    }
    if (here() !== id) return; // another page was chosen while it loaded
  }
  now = pages[id] || pages.home;
  document.title = now.title;
  document.body.classList.toggle("day", now.day);
  document.querySelector(".scene img").src = `places/${String(now.scene).padStart(2, "0")}.webp`;
  room.innerHTML = now.html;
  scrollTo({ top: 0, behavior: "instant" });
  room.focus({ preventScroll: true });
  dispatchEvent(new Event("resize")); // sets the light on the trail
}

document.querySelector("#open").addEventListener("submit", async (e) => {
  e.preventDefault();
  const button = e.target.querySelector("button"), code = document.querySelector("#code").value.toUpperCase().replace(/[^A-Z0-9]/g, "");
  button.disabled = true;
  said.textContent = "Opening…";
  try {
    const first = await lead(), usage = { name: "AES-GCM", length: 256 };
    const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(code), "PBKDF2", false, ["deriveKey"]);
    key = await crypto.subtle.deriveKey({ name: "PBKDF2", hash: "SHA-256", salt: bytes(first.salt), iterations: 600000 }, base, usage, false, ["decrypt"]);
    all = await unlock(bytes(first.iv), bytes(first.data));
    pages.home = all.home;
    D = { R: {}, V: {}, N: {}, W: {}, need };
    gate.remove();
    room.hidden = false;
    await show();
    rest().catch(() => {});
  } catch (err) {
    said.textContent = err.name === "OperationError" ? "That code did not open it. Check it and try again." : "The archive could not be loaded. Check your connection and try again.";
    button.disabled = false;
  }
});
addEventListener("hashchange", show);
