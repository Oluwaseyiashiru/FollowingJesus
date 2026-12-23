// The day begins at 6 PM the evening before, West Africa Time (UTC+1), so shift by 1 + 6 hours.
const dayKey = (now = new Date()) => new Date(now.getTime() + 7 * 36e5).toISOString().slice(5, 10);
const seen = () => { try { return JSON.parse(localStorage.getItem("fj-seen")) || []; } catch { return []; } };
const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];

const page = document.body.dataset.day;
if (page && !seen().includes(page)) {
  try { localStorage.setItem("fj-seen", JSON.stringify([...seen(), page])); } catch { /* private window: the lights stay unlit */ }
}
if ("go" in document.body.dataset) location.replace(`d/${dayKey()}.html`);

// A day's page: the light goes down the road as you read.
{
  const move = () => {
    const trail = $(".trail"); // the archive puts a day on the page later
    if (!trail) return;
    const b = trail.getBoundingClientRect();
    trail.style.setProperty("--p", Math.min(1, Math.max(0, (innerHeight * .45 - b.top) / b.height)));
  };
  addEventListener("scroll", move, { passive: true });
  addEventListener("resize", move);
  move();
}

// The year's road, on the home page
const dots = $$(".dots a");
if (dots.length) {
  const done = seen(), key = dayKey();
  dots.forEach((a) => { a.classList.toggle("seen", done.includes(a.dataset.k)); a.classList.toggle("today", a.dataset.k === key); });
  $("#go").href = `d/${key}.html`;
  $("#count").textContent = done.length ? `You have stopped at ${done.length} of 366 days on this device. Those lights are lit.` : "The large light is today. A light is lit when you have stopped there.";
}

const find = $("#find");
if (find) {
  const rows = $$(".year section li");
  const run = () => {
    const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    rows.forEach((r) => { r.hidden = !words.every((w) => r.dataset.t.includes(w)); n += !r.hidden; });
    $$(".year section").forEach((s) => { s.hidden = !s.querySelector("li:not([hidden])"); });
    $("#found").textContent = !words.length ? "" : n ? `${n} ${n === 1 ? "day" : "days"} found` : "No day has all of those words. Try one word, such as fear, work or John.";
  };
  find.addEventListener("input", run);
  run();
}

// The app: keep the pages on this device, and offer to install where the browser allows it
const worker = navigator.serviceWorker;
worker?.register(new URL("sw.js", document.currentScript.src)).then((reg) => {
  document.addEventListener("visibilitychange", () => { if (!document.hidden) reg.update().catch(() => {}); });
}).catch(() => {});
// A changed site shows at once, but an open archive is left alone, or it would ask for the code again
if (worker?.controller) worker.addEventListener("controllerchange", () => { if (!$("#room:not([hidden])")) location.reload(); });
const app = $("#app");
if (app) {
  app.hidden = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    const b = $("#install");
    b.hidden = false;
    b.onclick = () => { b.hidden = true; e.prompt(); };
  });
  addEventListener("appinstalled", () => { app.hidden = true; });
}
