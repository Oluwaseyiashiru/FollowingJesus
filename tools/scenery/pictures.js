// Draw the twelve month pictures (docs/places/) and the twelve hours (docs/hours/, named h01 to h12 below) with the home page's own flight.
// python3 tools/scenery/terrain.py LAND && node tools/scenery/pictures.js LAND [01,h12]   (needs Playwright, then Pillow for the last step)
// Two months have no place on a map: the road home (a story He told) and the City. They borrow hills in Israel.
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
const docs = path.join(__dirname, "../../docs"), land = path.resolve(process.argv[2]), only = process.argv[3]?.split(",");
const BOX = { antioch: [0.59765625, 0.3896484375, 0.6025390625, 0.39453125, 36.2], troas: [0.5703125, 0.376953125, 0.5751953125, 0.3818359375, 39.76], corinth: [0.560546875, 0.3837890625, 0.56640625, 0.388671875, 37.9] };
// latitude, longitude, the way we face, minutes after 6 PM, and the land when it is not in docs/scene/
const PIC = { "01": [32.868, 35.545, 152, 752], "02": [33.2486, 35.694, 32, 985], "03": [31.7785, 35.2295, 112, 1262], "04": [31.779, 35.229, 76, 735],
  "05": [32.56, 35.19, 248, 1384], "06": [31.772, 35.229, 128, 850], "07": [31.84, 35.12, 250, 1398], "08": [36.202, 36.16, 262, 24, "antioch"],
  "09": [39.757, 26.155, 236, 560, "troas"], "10": [37.906, 22.878, 18, 1010, "corinth"], "11": [41.013, 24.284, 222, 1345], "12": [31.66, 35.36, 80, 768] };
// the landmark of each month (docs/marks.js draws it)
const MARK = { "01": "boat", "02": "cliff", "03": "cross", "04": "garden", "05": "home", "06": "upper", "07": "table", "08": "street", "09": "boat", "10": "tent", "11": "home", "12": "city" };
// the hours stand where the home page's own list puts them
[...fs.readFileSync(path.join(docs, "index.html"), "utf8").matchAll(/data-m="(\d+)" data-at="([^"]+)" data-label="[^"]*" data-mark="(\w+)"/g)].forEach(([, m, at, mark], i) => { const n = "h" + String(i + 1).padStart(2, "0"); PIC[n] = [...at.split(",").map(Number), +m]; MARK[n] = mark; });
const TYPE = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".webp": "image/webp", ".png": "image/png", ".woff2": "font/woff2", ".svg": "image/svg+xml" };
(async () => {
  const server = http.createServer((q, r) => fs.readFile(path.join(docs, new URL(q.url, "http://x").pathname), (e, d) => { r.writeHead(e ? 404 : 200, { "content-type": TYPE[path.extname(q.url.split("?")[0])] || "" }); r.end(d); })).listen(0);
  const home = `http://localhost:${server.address().port}/index.html`, b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  for (const d of ["places", "hours"]) fs.mkdirSync(path.join(docs, d), { recursive: true });
  await Promise.all(Object.entries(PIC).filter(([n]) => !only || only.includes(n)).map(async ([n, [lat, lon, way, t, far]]) => {
    const p = await b.newPage({ viewport: { width: 1600, height: 1000 }, reducedMotion: "reduce" });
    p.on("pageerror", (e) => console.log(n, e.message));
    await p.route("**/index.html*", (r) => r.fulfill({ contentType: "text/html", body: fs.readFileSync(path.join(docs, "index.html"), "utf8").replace(/data-at="[^"]+" data-label="[^"]+" data-mark="\w+"/g, `data-at="${lat},${lon},${way}" data-label="" data-mark="${MARK[n]}"`).replace("</head>", "<style>.top,.say,.bar,#hero::after{display:none!important}</style></head>") }));
    if (far) {
      await p.route("**/scene/phil*", (r) => r.fulfill({ path: path.join(land, path.basename(r.request().url()).replace("phil", far)) }));
      await p.route("**/road.js", (r) => r.fulfill({ contentType: "text/javascript", body: fs.readFileSync(path.join(docs, "road.js"), "utf8").replace(/\[0\.564453125[^\]]+\], lat: [\d.]+/, `[${BOX[far].slice(0, 4)}], lat: ${BOX[far][4]}`) }));
    }
    await p.goto(`${home}?t=${t}`);
    await p.waitForSelector("#hero.live");
    await p.waitForTimeout(1500);
    await p.screenshot({ path: path.join(land, `${n}.png`) });
    const hour = n[0] === "h", box = hour ? "(510,0,1410,1000)" : "(0,0,1600,1000)"; // an hour is cut round the Light
    execFileSync("python3", ["-c", `import sys;from PIL import Image;Image.open(sys.argv[1]).convert('RGB').crop(${box}).save(sys.argv[2],quality=80,method=6)`, path.join(land, `${n}.png`), path.join(docs, hour ? "hours" : "places", `${n.replace("h", "")}.webp`)]);
  }));
  await b.close(); server.close();
})();
