// The day begins at 6 PM the evening before, West Africa Time (UTC+1), so shift by 1 + 6 hours.
const dayKey = (now = new Date()) => new Date(now.getTime() + 7 * 36e5).toISOString().slice(5, 10);
const seen = () => { try { return JSON.parse(localStorage.getItem("fj-seen")) || []; } catch { return []; } };

const page = document.body.dataset.day;
if (page && !seen().includes(page)) {
  try { localStorage.setItem("fj-seen", JSON.stringify([...seen(), page])); } catch { /* private window: the cloth stays pale */ }
}

const today = document.querySelector("#today");
if (today) {
  const key = dayKey(), url = `d/${key}.html`;
  document.querySelector("#go").href = url;
  fetch(url).then((r) => r.ok ? r.text() : Promise.reject(r.status)).then((html) => {
    today.replaceChildren(...new DOMParser().parseFromString(html, "text/html").querySelectorAll("[data-open]"));
  }).catch(() => { /* the plain link above still opens the page */ });
  const cloth = document.querySelector(".cloth"), done = seen();
  cloth.querySelectorAll("[data-k]").forEach((i) => {
    if (done.includes(i.dataset.k)) i.className = "seen";
    if (i.dataset.k === key) i.className = "now";
  });
  document.querySelector("#count").textContent =
    done.length ? `You have opened ${done.length} of 366 days on this device.` : "Open today's page to colour the first square.";
}

const find = document.querySelector("#find");
if (find) {
  const rows = [...document.querySelectorAll(".year section li")];
  const run = () => {
    const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    rows.forEach((r) => { r.hidden = !words.every((w) => r.dataset.t.includes(w)); n += !r.hidden; });
    document.querySelectorAll(".year section").forEach((s) => { s.hidden = !s.querySelector("li:not([hidden])"); });
    document.querySelector("#found").textContent = !words.length ? "" : n ? `${n} ${n === 1 ? "day" : "days"} found` : "No day has all of those words. Try one word, such as fear, work or John.";
  };
  find.addEventListener("input", run);
  run();
}
