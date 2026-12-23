// The Priest Archive. Everything is decrypted here in the browser, and only with the right code.
const gate = document.querySelector("#gate"), room = document.querySelector("#room"), told = document.querySelector("#told");
const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
let groups;

const el = (tag, text, to) => { const e = document.createElement(tag); if (text) e.textContent = text; to?.append(e); return e; };

function show() {
  if (!groups) return;
  const id = decodeURIComponent(location.hash.slice(1)), item = groups.flatMap((g) => g.items).find((i) => i.id === id);
  room.replaceChildren();
  room.classList.toggle("year", !item);
  el("h1", item ? item.title : "Priest Archive", room);
  if (item) {
    const back = el("a", "Back to the archive"); back.href = "#";
    el("p", "", room).append(back);
    if (item.page) {
      const f = el("iframe", "", room);
      f.title = item.title;
      f.srcdoc = item.page;
      // Inside a srcdoc frame, "#wealth" would load this page again, so scroll to the section instead.
      f.addEventListener("load", () => f.contentDocument.addEventListener("click", (e) => {
        const to = e.target.closest('a[href^="#"]');
        if (!to) return;
        e.preventDefault();
        f.contentDocument.getElementById(to.getAttribute("href").slice(1))?.scrollIntoView();
      }));
    } else room.insertAdjacentHTML("beforeend", item.html);
  } else {
    for (const g of groups) {
      const s = el("section", "", room); el("h2", g.name, s);
      const ol = el("ol", "", s);
      for (const i of g.items) { const a = el("a", "", el("li", "", ol)); a.href = `#${encodeURIComponent(i.id)}`; el("b", i.title, a); }
    }
  }
  scrollTo(0, 0);
  room.focus({ preventScroll: true });
}

document.querySelector("#open").addEventListener("submit", async (e) => {
  e.preventDefault();
  const button = e.target.querySelector("button"), code = document.querySelector("#code").value.toUpperCase().replace(/[^A-Z0-9]/g, "");
  button.disabled = true;
  told.textContent = "Opening…";
  try {
    const r = await fetch("archive.json");
    if (!r.ok) throw new Error("load");
    const box = await r.json(), usage = { name: "AES-GCM", length: 256 };
    const base = await crypto.subtle.importKey("raw", new TextEncoder().encode(code), "PBKDF2", false, ["deriveKey"]);
    const key = await crypto.subtle.deriveKey({ name: "PBKDF2", hash: "SHA-256", salt: bytes(box.salt), iterations: 600000 }, base, usage, false, ["decrypt"]);
    const open = await crypto.subtle.decrypt({ name: "AES-GCM", iv: bytes(box.iv) }, key, bytes(box.data));
    groups = JSON.parse(new TextDecoder().decode(open));
    gate.remove();
    room.hidden = false;
    show();
  } catch (err) {
    told.textContent = err.name === "OperationError" ? "That code did not open it. Check it and try again." : "The archive could not be loaded. Check your connection and try again.";
    button.disabled = false;
  }
});
addEventListener("hashchange", show);
