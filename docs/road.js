// The home page: a flight over the real land, sunset to sunset. t is minutes after 6 PM.
// The land comes from tools/scenery/terrain.py. Loaded as a module, so its names stay its own.
import { build } from "./marks.js";
const DAY = 1440,
  $ = (s) => document.querySelector(s);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  ss = (a, b, x) => {
    x = clamp((x - a) / (b - a));
    return x * x * (3 - 2 * x);
  },
  lerp = (a, b, k) => a + (b - a) * k;
const mx = (lon) => (lon + 180) / 360,
  my = (lat) => {
    const r = (lat * Math.PI) / 180;
    return (1 - Math.asinh(Math.tan(r)) / Math.PI) / 2;
  };
// the twelve places are read from the list lower down the page
const P = [...document.querySelectorAll("#places li")].map((li) => {
  const d = li.dataset,
    [lat, lon, hd] = d.at.split(",").map(Number);
  return {
    li,
    m: +d.m,
    lat,
    hd,
    x: mx(lon),
    y: my(lat),
    label: d.label,
    mark: d.mark,
    known: "known" in d,
    title: li.querySelector("b").textContent,
    when: d.when,
    v: d.v,
    r: d.r,
  };
});
const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
// minutes after 6 pm, zenith, horizon, sunlight
const SKY = [
  [0, "#1d2c4c", "#d8764a", 0.13],
  [60, "#101a33", "#7a4a55", 0.03],
  [150, "#070c18", "#16243c", 0],
  [360, "#04070f", "#0e1829", 0],
  [600, "#060b16", "#16273c", 0],
  [670, "#16263f", "#7c6a74", 0.06],
  [728, "#2c4a70", "#f0a868", 0.42],
  [790, "#4677a8", "#f1d6ae", 0.85],
  [900, "#3c74ad", "#cfdde2", 1],
  [1080, "#2f6aa8", "#c3d8e4", 1.1],
  [1170, "#355f8c", "#a9b3b8", 0.8],
  [1205, "#20283a", "#5a5355", 0.2],
  [1262, "#12141f", "#4a3033", 0.05],
  [1300, "#3b5f87", "#cdb592", 0.7],
  [1345, "#3a6390", "#eac18c", 0.8],
  [1400, "#2c4a74", "#f0a05c", 0.5],
  [1440, "#1d2c4c", "#d8764a", 0.13],
].map((s) => [s[0], hex(s[1]), hex(s[2]), s[3]]);
function sky(t) {
  let i = SKY.findIndex((s) => s[0] > t);
  if (i < 1) i = SKY.length - 1;
  const a = SKY[i - 1],
    b = SKY[i],
    k = (t - a[0]) / (b[0] - a[0]);
  return { z: a[1].map((v, j) => lerp(v, b[1][j], k)), h: a[2].map((v, j) => lerp(v, b[2][j], k)), L: lerp(a[3], b[3], k) };
}
const rgb = (c) => `rgb(${c.map((v) => Math.round(v * 255))})`;
// east, south, up
function lamp(alt, az) {
  alt *= Math.PI / 180;
  az *= Math.PI / 180;
  return [Math.sin(az) * Math.cos(alt), -Math.cos(az) * Math.cos(alt), Math.sin(alt)];
}
function sun(t) {
  const u = ((t < 500 ? t + DAY : t) - 722) / 722;
  return lamp(58 * Math.sign(Math.sin(Math.PI * u)) * Math.abs(Math.sin(Math.PI * u)) ** 1.35, 84 + 192 * u);
}
function moon(t) {
  const u = ((t < 500 ? t : t) - 20) / 720;
  return lamp(10.5 * Math.sin(Math.PI * clamp(u, 0.04, 0.96)), 118 + 148 * u);
}
// which leg of the road, and how far along it. The road rests a little at each place.
function leg(t) {
  let i = P.findLastIndex((p) => p.m <= t);
  const a = P[(i + 12) % 12],
    b = P[(i + 1) % 12];
  let s = a.m,
    e = b.m,
    tt = t;
  if (i < 0) {
    s -= DAY;
  }
  if (e <= s) e += DAY;
  if (i === 11) e = P[0].m + DAY;
  const f = clamp((tt - s) / (e - s));
  return { i: (i + 12) % 12, j: (i + 1) % 12, a, b, f, e: ss(0.1, 0.9, f) };
}
const still = matchMedia("(prefers-reduced-motion: reduce)");
let t = 0,
  shown = -1,
  opening = true,
  draw = () => {},
  playing = false,
  from = 0,
  to_ = 0,
  t0 = 0,
  dur = 0,
  restAt = 0,
  seen = true,
  dirty = true;
const near = () => {
  const g = leg(t);
  return g.f < 0.5 ? g.i : g.j;
};
// "Follow me" stays until the road moves
function say() {
  const k = near();
  P.forEach((p, i) => p.li.classList.toggle("now", i === k));
  if (opening || k === shown) return;
  const row = $("#places"), li = P[k].li;
  row.scrollTo({ left: li.offsetLeft - (row.clientWidth - li.offsetWidth) / 2 }); // on a phone the row of hours moves too
  shown = k;
  const p = P[k],
    b = $("#say");
  b.classList.remove("in");
  void b.offsetWidth;
  $("#say h1").textContent = p.title;
  $("#say .v").textContent = p.v;
  $("#say .r").innerHTML = `<button type="button" class="ref" data-r="${k + 1}">${p.r}</button>${p.known ? "" : ". The exact site is not known."}`;
  $("#say .w").textContent = p.when;
  b.classList.add("in");
}
const clock = (m) => {
  const h = (18 + Math.floor(m / 60)) % 24;
  return `${h % 12 || 12}:${String(Math.floor(m % 60)).padStart(2, "0")} ${h < 12 ? "am" : "pm"}`;
};
function set(v) {
  t = ((v % DAY) + DAY) % DAY;
  dirty = true;
  say();
  const r = $("#hour");
  r.value = Math.round(t);
  r.setAttribute("aria-valuetext", `${clock(t)}, ${P[near()].title}`);
  $("#clock").textContent = clock(t);
}
function glide(k, fwd = true) {
  opening = false;
  let d = P[k].m - t;
  if (fwd && d <= 0) d += DAY;
  if (!fwd && d >= 0) d -= DAY;
  if (still.matches) {
    set(P[k].m);
    return;
  }
  from = t;
  to_ = t + d;
  t0 = performance.now();
  dur = Math.min(9000, 4200 + Math.abs(d) * 8);
}
function walk(on) {
  playing = on;
  $("#play").textContent = on ? "Rest here" : "Walk on";
  $("#play").setAttribute("aria-pressed", on);
  restAt = performance.now();
}
const next = () => (P.findIndex((p) => p.m > t + 1) < 0 ? 0 : P.findIndex((p) => p.m > t + 1)),
  prev = () => {
    const i = P.findLastIndex((p) => p.m < t - 1);
    return i < 0 ? 11 : i;
  };
$("#next").onclick = () => {
  walk(false);
  glide(next());
};
$("#prev").onclick = () => {
  walk(false);
  glide(prev(), false);
};
$("#play").onclick = () => {
  walk(!playing);
  if (playing) glide(next());
  else dur = 0;
};
$("#hour").oninput = (e) => {
  walk(false);
  dur = 0;
  opening = false;
  set(+e.target.value);
};
new IntersectionObserver(([e]) => {
  seen = e.isIntersecting;
}).observe($("#hero"));
P.forEach(
  (p, i) =>
    (p.li.querySelector("button").onclick = () => {
      walk(false);
      $("#hero").scrollIntoView();
      glide(i, p.m >= t);
    }),
);
function tick(now) {
  requestAnimationFrame(tick);
  if (!seen) return;
  if (dur) {
    const k = clamp((now - t0) / dur),
      e = k < 0.5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2;
    set(from + (to_ - from) * e);
    if (k === 1) {
      dur = 0;
      set(to_);
      restAt = now;
    }
  } else if (playing && now - restAt > 5600) glide(next());
  if (dirty || !still.matches) {
    dirty = false;
    draw(now / 1000);
    pace(now);
  }
}
// a slow phone gets a softer picture, so that it still moves
let was = 0,
  slow = 0;
function pace(now) {
  const d = now - was;
  was = now;
  if (d > 200) return;
  slow = d > 34 ? slow + 1 : Math.max(0, slow - 1);
  if (slow > 40 && sharp > 0.45) {
    sharp *= 0.75;
    slow = 0;
    size();
  }
}
// opens at the visitor's own hour, or at the hour in the address (?t= minutes after 6 pm)
function start() {
  const h = new URLSearchParams(location.search).get("t"),
    n = new Date();
  if (h !== null) opening = false;
  set(h !== null ? +h : n.getHours() * 60 + n.getMinutes() - 1080);
  if (h === null && !still.matches)
    setTimeout(() => {
      if (opening && !playing && !dur) {
        walk(true);
        glide(next());
      }
    }, 5200);
  requestAnimationFrame(tick);
}
const img = (id) =>
  new Promise((r, no) => {
    const i = new Image();
    i.onload = () => r(i);
    i.onerror = no;
    i.src = `scene/${id}`;
  });
function prog(gl, v, f) {
  const p = gl.createProgram();
  for (const [k, s] of [
    [gl.VERTEX_SHADER, v],
    [gl.FRAGMENT_SHADER, f],
  ]) {
    const h = gl.createShader(k);
    gl.shaderSource(h, "#version 300 es\nprecision highp float;precision highp int;\n" + s);
    gl.compileShader(h);
    if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h));
    gl.attachShader(p, h);
  }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
  const c = {};
  return { p, u: (n) => (c[n] ??= gl.getUniformLocation(p, n)) };
}
function tex(gl, n, im, near) {
  gl.activeTexture(gl.TEXTURE0 + n);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, im);
  if (!near) gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, near ? gl.NEAREST : gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, near ? gl.NEAREST : gl.LINEAR);
  for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE);
}
function glow(c, x, y, r, a, col = "255,214,140") {
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, `rgba(255,250,235,${a})`);
  g.addColorStop(0.12, `rgba(${col},${a * 0.75})`);
  g.addColorStop(0.4, `rgba(${col},${a * 0.16})`);
  g.addColorStop(1, `rgba(${col},0)`);
  c.fillStyle = g;
  c.fillRect(x - r, y - r, r * 2, r * 2);
}
const cv = $("#gl"),
  ov = $("#ov"),
  c2 = ov.getContext("2d");
let gl,
  G,
  K,
  Q,
  land,
  sharp = 1,
  cols = 360,
  rows = 260;
const HV = {}; // heights kept here as well, so the camera stays above the ground
// the two pieces of land, as west, north, east and south on a 0 to 1 world map, with a middle latitude for the scale. Heights are drawn 1.9 times.
const REG = [
    { b: [0.59375, 0.3994140625, 0.6025390625, 0.41015625], lat: 31.774 },
    { b: [0.564453125, 0.3720703125, 0.5703125, 0.3779296875], lat: 41.013 },
  ],
  EX = 1.9;
P.forEach((p) => {
  p.rg = REG.findIndex(({ b }) => p.x > b[0] && p.x < b[2] && p.y > b[1] && p.y < b[3]);
});
const CIRC = 40075.016;
const COMMON = `uniform vec3 zen,hor,sunc;uniform vec3 sun,moon;uniform float L,time;
float h21(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.345);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.1+7.)*.27+vn(p*4.3+3.)*.15+vn(p*8.7)*.08;}
vec3 air(vec3 d){float u=max(d.z,0.);vec3 c=mix(hor,zen,pow(clamp(u*2.1,0.,1.),.55));float g=max(dot(d,normalize(sun)),0.);float low=1.-smoothstep(.0,.5,abs(sun.z));
 c+=sunc*(pow(g,6.)*.28*low+pow(g,60.)*.6+pow(g,900.)*.7)*smoothstep(-.16,.02,sun.z)*clamp(L*2.4,.0,1.);return c;}`;
// the landmarks
const MV = `layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec4 a;uniform vec3 at,eye;uniform vec2 turn;uniform float big;uniform vec3 fw,rt,up;uniform vec2 fov;out vec3 w,N,l;out vec4 col;
vec3 tn(vec3 v){return vec3(v.x*turn.x+v.y*turn.y,v.x*turn.y-v.y*turn.x,v.z);}
void main(){l=p;w=at+tn(p*big);vec3 v=w-eye;w.z-=dot(v.xy,v.xy)/12742.;v=w-eye;N=tn(n);col=a;float z=dot(v,fw);gl_Position=vec4(dot(v,rt)/fov.x,dot(v,up)/fov.y,z*1.002-.4,z);}`;
const MF =
  COMMON +
  `uniform vec3 eye,lp;uniform float fade;in vec3 w,N,l;in vec4 col;out vec4 o;
void main(){vec3 v=w-eye;float D=length(v);vec3 d=v/D,n=normalize(N);if(dot(n,d)>0.)n=-n;vec3 S=normalize(sun),M=normalize(moon);
 vec3 al=col.rgb*(.72+.56*fb(l.xz*26.+l.y*19.))*mix(.55,1.,smoothstep(-.02,.16,l.z));float ni=clamp(1.-L*4.,0.,1.);
 vec3 c=al*(mix(hor,zen,.5)*(.42+.26*n.z)*1.15+sunc*max(dot(n,S),0.)*smoothstep(-.03,.06,S.z)*1.5*min(L*1.6,1.2)+vec3(.36,.48,.68)*(max(dot(n,M),0.)*1.5+.3)*ni);
 vec3 q=lp-w;float r=length(q);c+=vec3(1.,.66,.30)*(al*1.1+.03)*(.35+.65*max(dot(n,q/r),0.))*exp(-r*.62)*2.4*mix(1.,.2,min(L,1.));
 c+=hor*pow(1.-abs(dot(n,d)),3.)*.22;
 c=mix(c,col.rgb*mix(1.15,.62,min(L,1.)),clamp(col.a,0.,1.));
 float fo=1.-exp(-pow(D/62.,1.35));c=mix(c,air(normalize(vec3(d.xy,.006))),fo);c/=max(1.,max(c.r,max(c.g,c.b)));o=vec4(c,fade);}`;
const SV = "out vec2 q;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);q=p;gl_Position=vec4(p,.99999,1);}";
const SF =
  COMMON +
  `in vec2 q;uniform vec3 fw,rt,up;uniform vec2 fov;out vec4 o;void main(){vec3 d=normalize(fw+rt*q.x*fov.x+up*q.y*fov.y);vec3 c=air(d);
 float n=clamp(1.-L*5.,0.,1.);vec2 sp=vec2(atan(d.x,d.y)*60.,asin(clamp(d.z,-1.,1.))*62.);vec2 i=floor(sp*2.2),f=fract(sp*2.2)-.5;float r=h21(i);vec2 of=(vec2(h21(i+3.),h21(i+9.))-.5)*.7;float st=smoothstep(.17,.0,length(f-of))*step(.86,r)*(.35+1.1*pow(h21(i+5.),4.));
 c+=vec3(.95,.97,1.)*st*n*smoothstep(.02,.3,d.z)*(.8+.2*sin(time*2.+r*90.));
 float m=dot(d,normalize(moon));c+=vec3(.86,.9,1.)*(smoothstep(.99985,.99989,m)*.9+pow(max(m,0.),1200.)*.25+pow(max(m,0.),40.)*.07)*n;
 // the angle jumps due north, so clouds there are measured from the south
 float cl=mix(fb(vec2(atan(d.x,d.y)*3.+time*.004,d.z*26.)),fb(vec2(atan(-d.x,-d.y)*3.+time*.004+40.,d.z*26.)),smoothstep(.1,.5,-d.y));cl=smoothstep(.50,.80,cl)*smoothstep(.02,.10,d.z)*(1.-smoothstep(.16,.42,d.z));c=mix(c,mix(hor*1.12,sunc,.25*L)+.03,cl*.42);
 float s=dot(d,normalize(sun));c/=max(1.,max(c.r,max(c.g,c.b)));c=mix(c,vec3(1.,.975,.9),smoothstep(.99955,.99972,s)*step(-.01,d.z)*clamp(L*5.,0.,1.));
 c+=(h21(gl_FragCoord.xy)-.5)/200.;o=vec4(c,1);}`;
const TV = `uniform sampler2D HT;uniform vec4 b;uniform vec2 cam;uniform float ez,hd,kx,ratio;uniform vec3 fw,rt,up;uniform vec2 fov;out vec3 w;out vec2 uv;
float g(ivec2 i){ivec2 m=textureSize(HT,0);vec2 c=texelFetch(HT,clamp(i,ivec2(0),m-1),0).rg*255.;return (c.r*256.+c.g)/8.-500.;}
float hgt(vec2 u){vec2 p=u*vec2(textureSize(HT,0))-.5;ivec2 i=ivec2(floor(p));vec2 f=p-floor(p);return mix(mix(g(i),g(i+ivec2(1,0)),f.x),mix(g(i+ivec2(0,1)),g(i+1),f.x),f.y);}
void main(){int c=gl_VertexID%360,r=gl_VertexID/360;float a=(float(c)/359.-.5)*2.*atan(fov.x*1.25),d=1.2*pow(110.,float(r)/259.);
 float an=hd+a;vec2 p=cam+vec2(sin(an),-cos(an))*d;uv=(p*kx-b.xy+b.xy*0.)/(b.zw-b.xy);
 float h=hgt(uv)/1000.*1.9;h-=d*d/12742.*1.0;w=vec3(p,h);vec3 v=vec3(p-cam,h-ez);float z=dot(v,fw);gl_Position=vec4(dot(v,rt)/fov.x,dot(v,up)/fov.y,z*1.002-.4,z);}`;
const TF =
  COMMON +
  `uniform sampler2D NT;uniform vec2 cam;uniform float ez,fade;uniform vec3 lp,mk;in vec3 w;in vec2 uv;out vec4 o;
void main(){vec3 v=vec3(w.xy-cam,w.z-ez);float D=length(v);vec3 d=v/D;vec4 a=texture(NT,uv);float land=smoothstep(.09,.15,a.b),e=clamp((a.b*255.-60.)/195.,0.,1.);
 vec3 n=vec3(a.rg*2.-1.,0.);n.z=sqrt(max(.04,1.-dot(n.xy,n.xy)));
 float nf=exp(-D/16.);vec2 q=w.xy*5.;float n0=fb(q),nx=fb(q+vec2(.13,0))-n0,ny=fb(q+vec2(0,.13))-n0;n.xy-=vec2(nx,ny)*1.5*nf;n=normalize(n);
 vec3 S=normalize(sun),M=normalize(moon);
 vec3 al=mix(vec3(.31,.33,.20),vec3(.56,.47,.33),smoothstep(.30,.62,e+.18*(fb(w.xy*.7)-.5)));al=mix(al,vec3(.66,.60,.50),smoothstep(.12,.45,length(n.xy))*.55);
 float trees=smoothstep(.55,.72,fb(w.xy*9.))*smoothstep(.45,.6,fb(w.xy*.9+4.));al=mix(al,vec3(.13,.17,.10),trees*.65*exp(-D/22.));
 float di=max(dot(n,S),0.)*smoothstep(-.03,.06,S.z);float mo=max(dot(n,M),0.);float N=clamp(1.-L*4.,0.,1.);
 vec3 amb=mix(hor,zen,.6)*(.34+.22*n.z);
 vec3 c=al*(amb*1.15+sunc*di*1.35*min(L*1.6,1.2)+vec3(.36,.48,.68)*(mo*1.25+.10)*N);
 vec2 sh=w.xy-mk.xy,sd=-normalize(S.xy+.0001);float al2=dot(sh,sd),ac=dot(sh,vec2(-sd.y,sd.x));c*=1.-mk.z*(.5*exp(-dot(sh,sh)*1.8)+.38*min(L*2.,1.)*smoothstep(-.03,.06,S.z)*exp(-ac*ac*2.6)*smoothstep(-.3,.2,al2)*exp(-max(al2,0.)*.8));
 vec3 wn=normalize(vec3((vn(w.xy*14.+time*.6)-.5)*.10,(vn(w.xy*14.-time*.5+9.)-.5)*.10,1.));vec3 rf=reflect(d,wn);rf.z=abs(rf.z);vec3 wa=mix(zen*.32,air(rf),.28+.72*pow(1.-max(-d.z,0.),4.));
 wa+=vec3(.75,.85,1.)*pow(max(dot(rf,M),0.),70.)*.9*N+sunc*pow(max(dot(rf,S),0.),160.)*.9*min(L*2.,1.);
 c=mix(wa,c,land);
 float r=length(w-lp);vec3 warm=vec3(1.,.66,.30);c+=warm*(al*.8+.12)*(exp(-r*r*1.3)*1.7+exp(-r*.9)*.35)*mix(1.,.22,min(L,1.));
 float fo=1.-exp(-pow(D/62.,1.35));fo=max(fo,smoothstep(80.,125.,D));vec2 ed=min(uv,1.-uv);fo=max(fo,1.-smoothstep(0.,.04,min(ed.x,ed.y)));c=mix(c,air(normalize(vec3(d.xy,.006))),fo);
 c=mix(air(normalize(vec3(d.xy,.02))),c,fade);c/=max(1.,max(c.r,max(c.g,c.b)));c+=(h21(gl_FragCoord.xy)-.5)/200.;o=vec4(c,1);}`;
let W = 0,
  H = 0,
  dpr = 1;
function size() {
  W = $("#hero").clientWidth;
  H = $("#hero").clientHeight;
  dpr = Math.min(2, devicePixelRatio);
  const g = Math.min(dpr, W > 900 ? 1.25 : 1.5) * sharp;
  cv.width = W * g;
  cv.height = H * g;
  ov.width = W * dpr;
  ov.height = H * dpr;
  dirty = true;
}
const hgt = (rg, x, y) => {
  const m = HV[rg],
    b = REG[rg].b,
    u = clamp((x - b[0]) / (b[2] - b[0])) * (m.w - 1),
    v = clamp((y - b[1]) / (b[3] - b[1])) * (m.h - 1),
    i = Math.floor(u),
    j = Math.floor(v),
    q = (a, c) => m.d[Math.min(m.h - 1, c) * m.w + Math.min(m.w - 1, a)];
  return (lerp(lerp(q(i, j), q(i + 1, j), u - i), lerp(q(i, j + 1), q(i + 1, j + 1), u - i), v - j) / 1000) * EX;
};
const norm = (v) => {
    const l = Math.hypot(...v);
    return v.map((x) => x / l);
  },
  cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
function paint(s) {
  const g = leg(t),
    k = sky(t),
    ra = g.a.rg,
    rb = g.b.rg;
  let rg = ra,
    x,
    y,
    fade = 1;
  if (ra === rb) {
    x = lerp(g.a.x, g.b.x, g.e);
    y = lerp(g.a.y, g.b.y, g.e);
  } else {
    const first = g.f < 0.5;
    rg = first ? ra : rb;
    const p = first ? g.a : g.b,
      o = first ? g.b : g.a,
      m = 0.0006 * (first ? ss(0.1, 0.5, g.f) : 1 - ss(0.5, 0.9, g.f)),
      l = Math.hypot(o.x - p.x, o.y - p.y);
    x = p.x + ((o.x - p.x) / l) * m;
    y = p.y + ((o.y - p.y) / l) * m;
    fade = first ? 1 - ss(0.25, 0.47, g.f) : ss(0.53, 0.75, g.f);
  }
  const b = REG[rg].b,
    KM = CIRC * Math.cos((REG[rg].lat * Math.PI) / 180); // flat kilometres
  const far = Math.hypot(g.a.x - g.b.x, g.a.y - g.b.y) * KM,
    rise = ra === rb ? Math.sin(Math.PI * g.e) * clamp(far / 60) : 0;
  let dh = ((g.b.hd - g.a.hd + 540) % 360) - 180;
  const hd = ((g.a.hd + dh * ss(0.05, 0.95, g.f) + (still.matches ? 0 : Math.sin(s * 0.07) * 3)) * Math.PI) / 180;
  const px = x * KM,
    py = y * KM,
    ph = hgt(rg, x, y),
    dist = 10.5 + rise * 10,
    cx = px - Math.sin(hd) * dist,
    cy = py + Math.cos(hd) * dist;
  let cz = Math.max(ph + 2.5 + rise * 3.5, hgt(rg, cx / KM, cy / KM) + 1.0);
  const lead = [px, py, ph + 0.12 - (dist * dist) / 12742];
  const asp = W / H,
    fv = asp > 1 ? 0.4 : 0.62,
    fov = [fv * asp, fv];
  const at = [px, py, ph + (asp > 1 ? 1.55 : 2.6)];
  let fw = norm([at[0] - cx, at[1] - cy, at[2] - cz]);
  const sh = asp > 1 ? 0.13 : -0.07; // room for the words on a wide screen, and for the landmark on a phone
  {
    const r = norm([Math.cos(hd), Math.sin(hd), 0]);
    fw = norm(fw.map((v, i) => v - r[i] * sh));
  }
  const rt = norm([-fw[1], fw[0], 0]),
    up = [0, 0, 0].map((_, i) => 0);
  {
    const c = cross(rt, fw);
    up[0] = c[0];
    up[1] = c[1];
    up[2] = c[2];
    if (up[2] < 0) up.forEach((v, i) => (up[i] = -v));
  }
  const S = sun(t),
    M = moon(t),
    low = 1 - ss(0, 0.45, S[2]),
    sc = [1, lerp(0.95, 0.62, low), lerp(0.88, 0.34, low)];
  gl.viewport(0, 0, cv.width, cv.height);
  gl.clear(gl.DEPTH_BUFFER_BIT | gl.COLOR_BUFFER_BIT);
  const both = (q) => {
    gl.useProgram(q.p);
    const u = q.u;
    gl.uniform3fv(u("zen"), k.z);
    gl.uniform3fv(u("hor"), k.h);
    gl.uniform3fv(u("sunc"), sc);
    gl.uniform3fv(u("sun"), S);
    gl.uniform3fv(u("moon"), M);
    gl.uniform1f(u("L"), k.L);
    gl.uniform1f(u("time"), still.matches ? 0 : s % 1000);
    gl.uniform3fv(u("fw"), fw);
    gl.uniform3fv(u("rt"), rt);
    gl.uniform3fv(u("up"), up);
    gl.uniform2fv(u("fov"), fov);
  };
  gl.disable(gl.DEPTH_TEST);
  both(K);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  gl.enable(gl.DEPTH_TEST);
  both(G);
  // the landmark we are leaving and the one we are coming to
  const one = g.a.x === g.b.x && g.a.mark === g.b.mark,
    marks = (one ? [[g.a, 1]] : [[g.a, 1 - ss(0.16, 0.42, g.f)], [g.b, ss(0.36, 0.66, g.f)]]).filter(([p, k]) => k > 0.01 && p.rg === rg && p.n),
    top = [...marks].sort((a, b) => b[1] - a[1])[0];
  // positions are sent relative to the region corner, or single precision would shake
  const ox = b[0] * KM,
    oy = b[1] * KM,
    u = G.u;
  gl.uniform1i(u("NT"), rg * 2);
  gl.uniform1i(u("HT"), rg * 2 + 1);
  gl.uniform4f(u("b"), 0, 0, b[2] - b[0], b[3] - b[1]);
  gl.uniform2f(u("cam"), cx - ox, cy - oy);
  gl.uniform1f(u("ez"), cz);
  gl.uniform1f(u("hd"), Math.atan2(fw[0], -fw[1]));
  gl.uniform1f(u("kx"), 1 / KM);
  gl.uniform1f(u("fade"), fade);
  gl.uniform3f(u("lp"), px - ox, py - oy, lead[2]);
  gl.uniform3f(u("mk"), top ? top[0].X - ox : 0, top ? top[0].Y - oy : 0, top ? top[1] : 0);
  gl.bindVertexArray(land);
  gl.drawElements(gl.TRIANGLES, (cols - 1) * (rows - 1) * 6, gl.UNSIGNED_INT, 0);
  both(Q);
  gl.uniform3f(Q.u("eye"), cx - ox, cy - oy, cz);
  gl.uniform3f(Q.u("lp"), px - ox, py - oy, lead[2] + 0.15);
  gl.uniform1f(Q.u("big"), BIG);
  for (const [p, k] of marks) {
    const a = (p.hd * Math.PI) / 180;
    gl.bindVertexArray(p.vao);
    gl.uniform3f(Q.u("at"), p.X - ox, p.Y - oy, p.Z);
    gl.uniform2f(Q.u("turn"), Math.cos(a), Math.sin(a));
    gl.uniform1f(Q.u("fade"), k * fade);
    // the depth goes first, so that a landmark fades as one solid thing
    gl.colorMask(false, false, false, false);
    gl.drawArrays(gl.TRIANGLES, 0, p.n);
    gl.colorMask(true, true, true, true);
    gl.depthFunc(gl.LEQUAL);
    gl.enable(gl.BLEND);
    gl.drawArrays(gl.TRIANGLES, 0, p.n);
    gl.disable(gl.BLEND);
    gl.depthFunc(gl.LESS);
  }
  gl.bindVertexArray(null);
  const pr = (X, Y, Z) => {
    const v = [X - cx, Y - cy, Z - cz],
      z = dot(v, fw);
    return z < 0.3 ? null : [(W / 2) * (1 + dot(v, rt) / z / fov[0]), (H / 2) * (1 - dot(v, up) / z / fov[1]), z];
  };
  const c = c2;
  c.setTransform(dpr, 0, 0, dpr, 0, 0);
  c.clearRect(0, 0, W, H);
  c.globalAlpha = fade;
  const D = Math.min(k.L, 1);
  // the company, following
  c.globalCompositeOperation = "lighter";
  const side = [Math.cos(hd), Math.sin(hd)];
  for (let i = 30; i > 0; i--) {
    const bk = 0.25 + i * 0.17,
      wv = Math.sin(i * 0.33 + 1.1) * 0.42 * Math.min(1, i / 6) + Math.sin(i * 4.1) * 0.1 + (still.matches ? 0 : Math.sin(s * 0.8 + i) * 0.015),
      sw = i * 0.055,
      X = px - Math.sin(hd) * bk + side[0] * (wv + sw),
      Y = py + Math.cos(hd) * bk + side[1] * (wv + sw),
      dd = Math.hypot(X - cx, Y - cy),
      q = pr(X, Y, hgt(rg, X / KM, Y / KM) + 0.03 - (dd * dd) / 12742);
    if (q) glow(c, q[0], q[1], ((H * 0.13) / q[2]) * (1 + 0.08 * Math.sin(s * 3 + i * 2)), 0.95);
  }
  const q = pr(...lead);
  if (q) {
    glow(c, q[0], q[1], H * (0.17 + 0.006 * Math.sin(s * 1.7)), lerp(1, 0.9, D));
    glow(c, q[0], q[1], H * 0.035, 1);
  }
  c.globalCompositeOperation = "source-over";
  // names of places standing in view
  c.font = `400 ${W < 700 ? 14 : 17}px 'Libre Caslon Display'`;
  const cur = near(),
    done = [];
  [cur, ...P.keys()].forEach((i, n) => {
    if ((n && i === cur) || !P[i].label || P[i].rg !== rg) return;
    const p = P[i],
      X = p.x * KM,
      Y = p.y * KM,
      dd = Math.hypot(X - cx, Y - cy);
    if (dd > 75 || (i !== cur && dd < 14)) return;
    const z = hgt(rg, p.x, p.y) - (dd * dd) / 12742,
      q = pr(X, Y, z);
    if (!q || q[0] < (i !== cur && W > 832 ? W * 0.52 : 20) || q[0] > W - 90) return;
    if (done.some((d) => Math.abs(d - q[0]) < (top ? 190 : 96))) return;
    const m = i === cur && marks.find((m) => m[0] === p),
      T = m && pr(p.X, p.Y, p.Z + (p.tall + 0.1) * BIG - ((p.X - cx) ** 2 + (p.Y - cy) ** 2) / 12742);
    done.push((T || q)[0]);
    c.shadowColor = "rgba(4,9,16,.95)";
    c.shadowBlur = 9;
    c.fillStyle = "#fff";
    if (T) {
      // the name stands over the landmark
      c.globalAlpha = fade * m[1];
      c.textAlign = "center";
      for (let z = 0; z < 3; z++) c.fillText(p.label, T[0], T[1] - 6);
      c.textAlign = "left";
      c.globalAlpha = fade;
      c.shadowBlur = 0;
      return;
    }
    c.shadowBlur = 0;
    const l = i === cur ? Math.min(H * 0.13, 96) : Math.min(H * 0.08, 56);
    c.strokeStyle = "rgba(255,255,255,.95)";
    c.lineWidth = 1.2;
    c.beginPath();
    c.moveTo(q[0], q[1] - (i === cur ? 12 : 2));
    c.lineTo(q[0], q[1] - l);
    c.stroke();
    c.shadowColor = "rgba(4,9,16,.95)";
    c.shadowBlur = 9;
    c.fillStyle = "#fff";
    for (let z = 0; z < 3; z++) c.fillText(p.label, q[0] + 8, q[1] - l + 12);
    c.shadowBlur = 0;
  });
  c.globalAlpha = 1;
}
// set a landmark on the land: a little past the place and to the right, so that the road leads up to it
const BIG = 1.35;
function stand(p) {
  if (!p.mark) return;
  const KM = CIRC * Math.cos((REG[p.rg].lat * Math.PI) / 180),
    a = (p.hd * Math.PI) / 180,
    go = (r, f) => [p.x * KM + Math.cos(a) * r + Math.sin(a) * f, p.y * KM + Math.sin(a) * r - Math.cos(a) * f],
    h = ([x, y]) => hgt(p.rg, x / KM, y / KM);
  [p.X, p.Y] = go(1.5, 0.9);
  p.Z = h([p.X, p.Y]);
  const v = build(p.mark, (x, y) => (h(go(1.5 + x * BIG, 0.9 + y * BIG)) - p.Z) / BIG);
  p.n = v.length / 10;
  p.tall = v.reduce((m, z, i) => (i % 10 === 2 && z > m ? z : m), 0);
  p.vao = gl.createVertexArray();
  gl.bindVertexArray(p.vao);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW);
  [3, 3, 4].forEach((n, i) => {
    gl.enableVertexAttribArray(i);
    gl.vertexAttribPointer(i, n, gl.FLOAT, false, 40, i * 12);
  });
}
async function open() {
  gl = cv.getContext("webgl2", { antialias: true });
  if (!gl) return;
  G = prog(gl, TV, TF);
  K = prog(gl, SV, SF);
  Q = prog(gl, MV, MF);
  gl.blendFuncSeparate(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA, gl.ONE, gl.ONE);
  const I = await Promise.all(["land.webp", "land_h.png", "phil.webp", "phil_h.png"].map(img));
  I.forEach((m, i) => tex(gl, i, m, i % 2));
  [I[1], I[3]].forEach((m, i) => {
    const c = document.createElement("canvas");
    c.width = m.width;
    c.height = m.height;
    const x = c.getContext("2d", { willReadFrequently: true });
    x.drawImage(m, 0, 0);
    const d = x.getImageData(0, 0, m.width, m.height).data,
      o = new Float32Array(m.width * m.height);
    for (let j = 0; j < o.length; j++) o[j] = (d[j * 4] * 256 + d[j * 4 + 1]) / 8 - 500;
    HV[i] = { w: m.width, h: m.height, d: o };
  });
  const ix = new Uint32Array((cols - 1) * (rows - 1) * 6);
  let n = 0;
  for (let r = 0; r < rows - 1; r++)
    for (let c = 0; c < cols - 1; c++) {
      const a = r * cols + c;
      ix.set([a, a + 1, a + cols, a + 1, a + cols + 1, a + cols], n);
      n += 6;
    }
  land = gl.createVertexArray();
  gl.bindVertexArray(land);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW);
  P.forEach(stand);
  gl.bindVertexArray(null);
  await document.fonts.load("400 14px 'Libre Caslon Display'");
  size();
  addEventListener("resize", size);
  draw = paint;
  $("#hero").classList.add("live");
}
const st = [];
for (let i = 0; i <= 24; i++) {
  const k = sky((i / 24) * DAY);
  st.push(rgb(k.h.map((v, j) => lerp(v, k.z[j], 0.3))) + ` ${(i / 24) * 100}%`);
}
$("#hour").style.setProperty("--dial", `linear-gradient(90deg,${st})`);
let dx = null;
ov.onpointerdown = (e) => {
  dx = e.clientX;
  ov.setPointerCapture(e.pointerId);
  walk(false);
  dur = 0;
  opening = false;
};
ov.onpointermove = (e) => {
  if (dx === null) return;
  set(t + (dx - e.clientX) * 0.35);
  dx = e.clientX;
};
ov.onpointerup = ov.onpointercancel = () => (dx = null);
// without WebGL 2 the still picture stays, and the words still walk
start();
open().catch((e) => console.warn("The moving land could not be drawn:", e.message));
