// The day begins at 6 PM the evening before, West Africa Time (UTC+1), so shift by 1 + 6 hours.
const dayKey = (now = new Date()) => new Date(now.getTime() + 7 * 36e5).toISOString().slice(5, 10);
const seen = () => { try { return JSON.parse(localStorage.getItem("fj-seen")) || []; } catch { return []; } };
const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const still = matchMedia("(prefers-reduced-motion: reduce)");

const page = document.body.dataset.day;
if (page && !seen().includes(page)) {
  try { localStorage.setItem("fj-seen", JSON.stringify([...seen(), page])); } catch { /* private window: the stones stay plain */ }
}
if ("go" in document.body.dataset) location.replace(`d/${dayKey()}.html`);

// A day's page: the light goes down the road as you read.
const trail = $(".trail");
if (trail) {
  const move = () => {
    const b = trail.getBoundingClientRect();
    trail.style.setProperty("--p", Math.min(1, Math.max(0, (innerHeight * .45 - b.top) / b.height)));
  };
  addEventListener("scroll", move, { passive: true });
  addEventListener("resize", move);
  move();
}

// The home page: the world turns once a day. t is minutes after 6 PM.
const sky = $("#sky");
if (sky) {
  const DAY = 1440;
  // [minutes after 6 PM, sky top, middle, horizon, daylight 0-1, is the writing dark]
  const SKY = [
    [0, "#3a2a72", "#a8487a", "#ff8a4c", .5, 0], [75, "#1f1f5e", "#5b3280", "#c2527a", .22, 0], [180, "#0b1242", "#172764", "#2c4a8f", .05, 0],
    [360, "#060b30", "#0d1c56", "#1d4a8a", 0, 0], [570, "#081138", "#123065", "#23719a", .04, 0], [650, "#1c2560", "#5a4590", "#e07d8c", .25, 0],
    [715, "#4b56a8", "#c87a9c", "#ffc27a", .6, 0], [745, "#8fb4ea", "#ffd0a8", "#ffe39a", .8, 1], [820, "#7cc6f2", "#b9e4f7", "#fdf0c8", .95, 1],
    [1080, "#5cb8f0", "#a4dcf7", "#e6f7f5", 1, 1], [1150, "#5cb8f0", "#a4dcf7", "#e6f7f5", 1, 1], [1195, "#3d4570", "#5b5578", "#8a6a74", .3, 0],
    [1262, "#1d1a3a", "#3f2c4d", "#83434f", .14, 0], [1300, "#7fb4e0", "#cfe0ea", "#ffe0a0", .75, 1], [1345, "#86bfea", "#f3dcb4", "#ffc56e", .85, 1],
    [1380, "#5a52a0", "#c4668a", "#ffa65c", .7, 0], [1440, "#3a2a72", "#a8487a", "#ff8a4c", .5, 0]];
  const LAND = { // night, day
    far: ["#16265e", "#58ad92"], ground: ["#152a55", "#2c7a55"], ground2: ["#0f1f45", "#226548"], road: ["#4c5a8e", "#e9c78d"], dust: ["#33427a", "#c79b5c"],
    stone: ["#6f78b0", "#f5e0ba"], stone2: ["#4a5591", "#d3ad79"], leaf: ["#1d4a62", "#2f9454"], leaf2: ["#2b6476", "#62c070"], wood: ["#3b3560", "#7b4a2a"],
    water: ["#1f5590", "#2f9fd0"], foam: ["#7fa6d8", "#ffffff"], sail: ["#a9b4dc", "#fff6e0"], sail2: ["#7c89bd", "#f0d9b0"], hill: ["#26427a", "#5aa06a"], cloth: ["#8a3f63", "#e4572e"], cloth2: ["#6a3058", "#c2401d"] };
  const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const mix = (a, b, k) => { a = rgb(a); b = rgb(b); return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k))})`; };
  const world = $(".world"), spin = $("#spin"), far = $("#far"), stars = $("#stars"), hour = $("#hour"), say = $("#say"), play = $("#play");
  const things = $$("#spin [data-a]").map((g) => [g, +g.dataset.a]);
  const places = $$("#places li").map((li) => ({ li, m: +li.dataset.m, title: li.querySelector("b").textContent, when: li.querySelector("span").textContent, v: li.querySelector("q").textContent, r: li.querySelector("cite").textContent }));
  const who = $$(".sky .who").reverse(); // the first person first

  stars.innerHTML = Array.from({ length: 150 }, (_, i) => { // the same sky each time
    const a = i * 137.5, d = 640 + (i * 97) % 470;
    return `<circle cx="${(Math.cos(a) * d).toFixed()}" cy="${(Math.sin(a) * d).toFixed()}" r="${(1 + (i % 5) * .45).toFixed(1)}" fill="${i % 6 ? "#fff" : "#ffe3a8"}"/>`;
  }).join("");
  hour.style.setProperty("--dial", `linear-gradient(90deg,${SKY.map((s) => `${s[2]} ${(s[0] / DAY * 100).toFixed(1)}%`)})`);
  places.forEach((p) => p.li.style.setProperty("--sky", SKY.reduce((a, s) => Math.abs(s[0] - p.m) < Math.abs(a[0] - p.m) ? s : a)[2]));

  let t = 0, shown = null, playing = false, glide = null, rest = 0, last = 0, awake = true, touched = false;
  const clock = (m) => new Date(2000, 0, 1, 18, Math.round(m)).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });

  const draw = () => {
    const i = Math.max(1, SKY.findIndex((s) => s[0] > t)), a = SKY[i - 1], b = SKY[i], k = (t - a[0]) / (b[0] - a[0]), L = a[4] + (b[4] - a[4]) * k;
    const set = (n, v) => sky.style.setProperty(n, v);
    set("--s1", mix(a[1], b[1], k)); set("--s2", mix(a[2], b[2], k)); set("--s3", mix(a[3], b[3], k));
    document.body.style.setProperty("--on", (k < .5 ? a : b)[5] ? "#17224f" : "#fff");
    for (const n in LAND) set(`--${n}`, mix(...LAND[n], L));
    const turn = t / DAY * 360 - 4; // a place rests just ahead of the people
    spin.setAttribute("transform", `rotate(${-turn})`);
    far.setAttribute("transform", `rotate(${-turn / 2})`);
    stars.setAttribute("transform", `rotate(${-turn / 5})`);
    stars.setAttribute("opacity", Math.max(0, 1 - L * 2.2));
    things.forEach(([g, deg]) => { const d = Math.abs((deg - turn + 540) % 360 - 180); g.style.display = d < 78 ? "" : "none"; });
    const arc = (h) => `translate(${Math.sin(h) * 470 + 60} ${-600 - Math.cos(h) * 215})`;
    $("#sun").setAttribute("transform", arc((t - 1080) / DAY * 2 * Math.PI)); $("#sun").setAttribute("opacity", Math.min(1, L * 1.6)); $("#moon").setAttribute("transform", arc((t - 360) / DAY * 2 * Math.PI));
    const n = 1 + places.filter((p) => p.m <= t + 6).length;
    who.forEach((g, j) => g.classList.toggle("wait", j >= n));
    hour.value = t;
    const near = places.find((p) => Math.abs(p.m - t) < 16);
    hour.setAttribute("aria-valuetext", near ? `${clock(t)}, ${near.title}` : clock(t));
    if (near && near !== shown) tell(near);
  };
  const tell = (p) => {
    shown = p;
    places.forEach((q) => q.li.classList.toggle("now", q === p));
    say.classList.add("out");
    setTimeout(() => {
      if (shown !== p) return;
      say.replaceChildren(...[["h2", "", p.title], ["p", "v", p.v], ["p", "r", `${p.r}. ${p.when}`]].map(([tag, c, text]) => Object.assign(document.createElement(tag), { className: c, textContent: text })));
      say.classList.remove("out");
    }, still.matches ? 0 : 350);
  };

  const frame = (now) => {
    const dt = Math.min(60, now - last); last = now;
    let moving = false;
    if (glide) {
      glide.k = Math.min(1, glide.k + dt / glide.ms);
      const e = glide.k < .5 ? 2 * glide.k ** 2 : 1 - (2 - 2 * glide.k) ** 2 / 2;
      t = (glide.from + glide.by * e + DAY) % DAY;
      moving = true;
      if (glide.k === 1) { glide = null; rest = 5200; }
    } else if (playing) {
      if (rest > 0) rest -= dt;
      else {
        const was = t; t += dt * .022; moving = true;
        const stop = places.find((p) => was < p.m && t >= p.m);
        if (stop) { t = stop.m; rest = 5200; }
        t %= DAY;
      }
    }
    world.classList.toggle("walking", moving);
    if (moving) draw();
    if (awake && (playing || glide)) requestAnimationFrame(frame); else last = 0;
  };
  const go = () => { if (!last && awake) { last = performance.now(); requestAnimationFrame(frame); } };
  const walk = (on) => {
    playing = on; rest = 0;
    play.textContent = on ? "Rest here" : "Start walking"; play.setAttribute("aria-pressed", on);
    go();
  };
  const to = (m, back) => {
    let by = (m - t + DAY) % DAY;
    if (back && by) by -= DAY;
    if (still.matches) { t = m; draw(); return; }
    glide = { from: t, by, k: 0, ms: 900 + Math.abs(by) * 3.4 }; go();
  };
  play.onclick = () => walk(!playing);
  $("#next").onclick = () => to((places.find((p) => p.m > t + 1) || places[0]).m);
  $("#prev").onclick = () => to((places.findLast((p) => p.m < t - 1) || places.at(-1)).m, true);
  hour.oninput = () => { glide = null; walk(false); t = +hour.value; draw(); };
  places.forEach((p) => p.li.querySelector("button").onclick = () => { touched = true; walk(false); sky.scrollIntoView(); to(p.m, p.m < t); });
  let x = null;
  world.onpointerdown = (e) => { x = e.clientX; glide = null; walk(false); world.setPointerCapture(e.pointerId); };
  world.onpointermove = (e) => { if (x === null) return; t = (t + (x - e.clientX) * .33 + DAY) % DAY; x = e.clientX; draw(); };
  world.onpointerup = world.onpointercancel = () => { x = null; };
  for (const e of ["pointerdown", "keydown"]) sky.addEventListener(e, () => { touched = true; }, { capture: true });
  let onScreen = true;
  const wake = () => { awake = onScreen && !document.hidden; go(); };
  new IntersectionObserver(([e]) => { onScreen = e.isIntersecting; wake(); }).observe(sky);
  document.addEventListener("visibilitychange", wake);

  // Open at the visitor's own hour, let them read "Follow me", then set off.
  const now = new Date(), key = dayKey();
  t = (now.getHours() * 60 + now.getMinutes() - 1080 + DAY) % DAY;
  shown = places.find((p) => Math.abs(p.m - t) < 16) || null;
  draw();
  shown = null; // so that place still speaks once the walk begins
  if (!still.matches) setTimeout(() => { if (!touched) walk(true); }, 4200);

  // The year's road
  const done = seen(), here = $(`.dots [data-k="${key}"] circle`), all = $$(".dots a");
  all.forEach((a) => a.classList.toggle("seen", done.includes(a.dataset.k)));
  $("#go").href = `d/${key}.html`;
  $("#count").textContent = done.length ? `You have stopped at ${done.length} of 366 days on this device. Those stones are red.` : "The people on the road are at today. A stone turns red when you have stopped there.";
  const g = $("#here"); g.setAttribute("transform", `translate(${here.getAttribute("cx")} ${here.getAttribute("cy")})`); g.removeAttribute("hidden");
  new IntersectionObserver(([e], me) => {
    if (!e.isIntersecting) return;
    me.disconnect();
    const road = $("#gone"), p = { x: +here.getAttribute("cx"), y: +here.getAttribute("cy") };
    let s = 0, q; // go along the road until the people are reached
    do { q = road.getPointAtLength(s += 8); } while (Math.hypot(q.x - p.x, q.y - p.y) > 10 && s < 1e5);
    road.setAttribute("stroke-dasharray", `${s} 99999`);
  }, { rootMargin: "-20% 0px" }).observe($(".map"));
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
