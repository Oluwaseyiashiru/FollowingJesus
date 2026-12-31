// oluwaseyiashiru.com is the one public address. The old one sends people there, unless there is no internet and only the saved copy can open
if (location.hostname.endsWith("github.io") && navigator.onLine) location.replace(location.href.replace(/^.*?\/docs\//, "https://oluwaseyiashiru.com/followingjesus/"));

// The day begins at 6 PM the evening before, West Africa Time (UTC+1), so shift by 1 + 6 hours.
const today = (now = new Date()) => new Date(now.getTime() + 7 * 36e5).toISOString().slice(0, 10);
const dayKey = () => today().slice(5);
const seen = () => { try { return JSON.parse(localStorage.getItem("fj-seen")) || []; } catch { return []; } };
const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];

// The Hebrew date beside each day. A day of the first year has no year of its own, so take the one that brings its month nearest to today
const SPELL = { Tishri: "Tishrei", Heshvan: "Cheshvan", Iyar: "Iyyar", Tamuz: "Tammuz" }; // as the Shabbat notes write them
const hebrew = (key, now = new Date()) => {
  const [d, m, own] = key.split("-").map(Number).reverse(), y = own || now.getUTCFullYear();
  const far = (t) => Math.abs(Date.UTC(t.getUTCFullYear(), m - 1, 15) - now);
  const on = (own ? [0] : [0, 1, -1, 2, -2, 3, -3, 4, -4]).map((n) => new Date(Date.UTC(y + n, m - 1, d))).filter((t) => t.getUTCDate() === d) // 29 February is not in every year
    .reduce((a, b) => (far(b) < far(a) ? b : a));
  const at = Object.fromEntries(new Intl.DateTimeFormat("en-u-ca-hebrew", { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }).formatToParts(on).map((x) => [x.type, x.value]));
  return { day: at.day, month: SPELL[at.month] || at.month, year: at.year };
};
const written = (key) => { const h = hebrew(key); return `${h.day} ${h.month} ${h.year}`; };
const hebrewMonths = (keys) => { // such as "Kislev and Tevet 5787"
  const all = keys.filter((k) => !k.endsWith("02-29")).map((k) => hebrew(k)), years = [...new Set(all.map((h) => h.year))];
  return years.map((y) => `${[...new Set(all.filter((h) => h.year === y).map((h) => h.month))].join(" and ")} ${y}`).join(", ");
};

const page = document.body.dataset.day;
if (page && !seen().includes(page)) {
  try { localStorage.setItem("fj-seen", JSON.stringify([...seen(), page])); } catch { /* private window: the lights stay unlit */ }
}
if (page) $(".date").append(`, ${written(page)}`);
const last = document.body.dataset.go; // the last day written for 2027. Any other day opens the first year's page
if (last) location.replace(`d/${today() >= "2027-01-01" && today() <= last ? today() : dayKey()}.html`);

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
  const kept = seen(), done = dots.filter((a) => kept.includes(a.dataset.k)).map((a) => a.dataset.k);
  const now = dots.find((a) => a.dataset.k.endsWith(dayKey())) || dots[0], key = now.dataset.k; // 29 February is not on this road
  dots.forEach((a) => { a.classList.toggle("seen", done.includes(a.dataset.k)); a.classList.toggle("today", a.dataset.k === key); });
  $("#go").href = `d/${key}.html`;
  $("#go").insertAdjacentHTML("afterend", `<span class="both">${now.title}<br>${written(key)}</span>`);
  $$(".month").forEach((s) => { s.querySelector("h3").insertAdjacentHTML("afterend", `<p class="heb">${hebrewMonths([...s.querySelectorAll(".dots a")].map((a) => a.dataset.k))}</p>`); });
  dots.forEach((a) => { a.title += `, ${written(a.dataset.k)}`; });
  $("#count").textContent = done.length ? `You have stopped at ${done.length} of ${dots.length} days on this device. Those lights are lit.` : "The large light is today. A light is lit when you have stopped there.";
}

const find = $("#find");
if (find) {
  const rows = $$(".year section li");
  const keyOf = (r) => r.querySelector("a").getAttribute("href").slice(2, -5);
  $$(".year section").forEach((s) => { s.querySelector("h2").insertAdjacentHTML("afterend", `<p class="heb">${hebrewMonths([...s.querySelectorAll("li")].map(keyOf))}</p>`); });
  rows.forEach((r) => {
    const h = written(keyOf(r));
    r.dataset.t += ` ${h.toLowerCase()}`; // so "tevet" finds its days
    r.querySelector("a").insertAdjacentHTML("beforeend", `<span>${h}</span>`);
  });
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
