// The Priest Archive. Everything is decrypted here in the browser, and only with the right code.
const gate = document.querySelector("#gate"), room = document.querySelector("#room"), said = document.querySelector("#said");
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
let pages, now;

function show() {
  if (!pages) return;
  const id = decodeURIComponent(location.hash.slice(1)) || "home";
  if (!pages[id] && now) return; // a section of the page that is open, and the browser scrolls to it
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
    const r = await fetch("archive.json");
    if (!r.ok) throw new Error("load");
    const box = await r.json(), usage = { name: "AES-GCM", length: 256 };
    const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(code), "PBKDF2", false, ["deriveKey"]);
    const key = await crypto.subtle.deriveKey({ name: "PBKDF2", hash: "SHA-256", salt: bytes(box.salt), iterations: 600000 }, base, usage, false, ["decrypt"]);
    const open = await crypto.subtle.decrypt({ name: "AES-GCM", iv: bytes(box.iv) }, key, bytes(box.data));
    const all = await new Response(new Blob([open]).stream().pipeThrough(new DecompressionStream("gzip"))).json();
    pages = all.pages;
    D = all.opens; // study.js reads the verses and words from here
    gate.remove();
    room.hidden = false;
    show();
  } catch (err) {
    said.textContent = err.name === "OperationError" ? "That code did not open it. Check it and try again." : "The archive could not be loaded. Check your connection and try again.";
    button.disabled = false;
  }
});
addEventListener("hashchange", show);
