// The landmarks that stand on the road, such as the cross and the garden. Each is a small solid shape that the sun, the moon and the Light fall on.
// They are drawn far larger than life so that they can be seen. x is right, y is away from us, z is up, and 1 is about a kilometre.
const STONE = [0.6, 0.53, 0.41], PALE = [0.72, 0.66, 0.54], ROCK = [0.44, 0.39, 0.31], WOOD = [0.23, 0.15, 0.09], LEAF = [0.21, 0.27, 0.14], DARK = [0.03, 0.025, 0.02], LAMP = [1, 0.64, 0.27], CLOTH = [0.5, 0.4, 0.29], SAIL = [0.78, 0.71, 0.58], CLAY = [0.5, 0.29, 0.17], GOLD = [0.95, 0.76, 0.42];

// ground(x, y) is the height of the land there, against the height at the middle
export function build(name, ground) {
  const out = [], sub = (a, b) => a.map((v, i) => v - b[i]), add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k),
    unit = (v) => v.map((x) => x / (Math.hypot(...v) || 1)), X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  let ox = 0, oy = 0, oz = 0, c = 1, s = 0;
  const put = (p, n, col, e) => out.push(ox + p[0] * c - p[1] * s, oy + p[0] * s + p[1] * c, oz + p[2], n[0] * c - n[1] * s, n[0] * s + n[1] * c, n[2], ...col, e);
  // put what fn draws on the land at x, y, turned by a
  const at = (x, y, a, fn, z = 0) => {
    [ox, oy, oz, c, s] = [x, y, ground(x, y) + z, Math.cos(a), Math.sin(a)];
    fn();
    [ox, oy, oz, c, s] = [0, 0, 0, 1, 0];
  };
  const face = (pts, col, e = 0) => {
    const n = unit(X(sub(pts[1], pts[0]), sub(pts[2], pts[0])));
    for (let i = 1; i < pts.length - 1; i++) for (const p of [pts[0], pts[i], pts[i + 1]]) put(p, n, col, e);
  };
  const box = (x, y, z, w, d, h, col, e = 0, top = 1) => {
    const q = (k, z) => [[-w, -d], [w, -d], [w, d], [-w, d]].map(([a, b]) => [x + (a / 2) * k, y + (b / 2) * k, z]), lo = q(1, z), hi = q(top, z + h);
    for (let i = 0; i < 4; i++) face([lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]], col, e);
    face(hi, col, e);
  };
  const rod = (p, q, r, r2, col, n = 10, e = 0) => {
    const d = unit(sub(q, p)), u = unit(X(d, Math.abs(d[2]) > 0.9 ? [1, 0, 0] : [0, 0, 1])), v = X(d, u),
      dir = (i) => add(u.map((k) => k * Math.cos((i / n) * 6.2832)), v, Math.sin((i / n) * 6.2832));
    for (let i = 0; i < n; i++) {
      const a = dir(i), b = dir(i + 1), A = add(p, a, r), B = add(p, b, r), C = add(q, b, r2), D = add(q, a, r2);
      for (const [w, m] of [[A, a], [B, b], [C, b], [A, a], [C, b], [D, a]]) put(w, m, col, e);
      face([q, D, C], col, e);
      face([p, A, B], col, e);
    }
  };
  // a round shape, roughened: leaves when it is soft, rock when it is flat
  const blob = (x, y, z, rx, ry, rz, col, rough = 0.12, flat = false, n = 12) => {
    const P = (i, j) => {
      const a = ((i % n) / n) * 6.2832, b = (j / 7) * Math.PI, d = [Math.cos(a) * Math.sin(b), Math.sin(a) * Math.sin(b), Math.cos(b)],
        k = 1 + rough * (j && j < 7 ? Math.sin((i % n) * 2.7 + j * 4.1 + x * 31) + Math.sin((i % n) * 5.3 - j * 2.3 + y * 17) : 0);
      return [[x + d[0] * rx * k, y + d[1] * ry * k, z + d[2] * rz * k], unit([d[0] / rx, d[1] / ry, d[2] / rz])];
    };
    for (let i = 0; i < n; i++) for (let j = 0; j < 7; j++) {
      const q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)];
      for (const t of [[0, 1, 2], [0, 2, 3]]) flat ? face(t.map((k) => q[k][0]), col) : t.forEach((k) => put(...q[k], col, 0));
    }
  };
  // an opening with a round head, on a wall that faces us
  const arch = (x, y, z, w, h, col, e = 0) => {
    const p = [[x - w / 2, y, z], [x + w / 2, y, z]];
    for (let i = 0; i <= 8; i++) p.push([x + (Math.cos((i / 8) * Math.PI) * w) / 2, y, z + h - w / 2 + (Math.sin((i / 8) * Math.PI) * w) / 2]);
    face(p, col, e);
  };
  const olive = (k) => {
    rod([0, 0, -0.1], [0.05 * k, 0, 0.2 * k], 0.05 * k, 0.035 * k, WOOD);
    rod([0.05 * k, 0, 0.18 * k], [-0.12 * k, 0, 0.38 * k], 0.028 * k, 0.015 * k, WOOD, 6);
    rod([0.05 * k, 0, 0.18 * k], [0.2 * k, 0, 0.38 * k], 0.028 * k, 0.015 * k, WOOD, 6);
    for (const [x, y, z, r] of [[-0.16, 0, 0.44, 0.17], [0.2, 0.03, 0.45, 0.18], [0.02, 0.05, 0.55, 0.2], [0.03, -0.1, 0.42, 0.15]]) blob(x * k, y * k, z * k, r * k * 1.15, r * k, r * k * 0.72, LEAF, 0.1);
  };
  const cypress = (k) => {
    rod([0, 0, -0.1], [0, 0, 0.12 * k], 0.02 * k, 0.02 * k, WOOD, 6);
    blob(0, 0, 0.48 * k, 0.1 * k, 0.1 * k, 0.42 * k, [0.1, 0.15, 0.08], 0.05);
  };
  const palm = (k, lean = 0.1) => {
    const top = [lean * k, 0, 0.78 * k];
    rod([0, 0, -0.1], [lean * 0.4 * k, 0, 0.4 * k], 0.032 * k, 0.026 * k, WOOD, 7);
    rod([lean * 0.4 * k, 0, 0.4 * k], top, 0.026 * k, 0.02 * k, WOOD, 7);
    for (let i = 0; i < 11; i++) {
      const a = i * 0.571 + 0.2, d = [Math.cos(a), Math.sin(a), 0], w = [-Math.sin(a) * 0.035 * k, Math.cos(a) * 0.035 * k, 0], q = (r, z) => add([top[0], top[1], top[2] + z * k], d, r * k),
        up = i % 2 ? 0.1 : 0.04;
      face([top, add(q(0.17, up), w), q(0.34, up - 0.08), add(q(0.17, up), w, -1)], LEAF);
      face([add(q(0.2, up), w), q(0.4, up - 0.24), add(q(0.2, up), w, -1)], LEAF);
    }
  };
  // a flat-roofed house, open to us, with a lamp inside
  const house = (w, d, h, door = 0.24, col = STONE) => {
    box(0, 0, -0.4, w, d, h + 0.4, col);
    for (const [x, y, a, b] of [[0, -d / 2, w, 0.03], [0, d / 2, w, 0.03], [-w / 2, 0, 0.03, d], [w / 2, 0, 0.03, d]]) box(x, y, h, a + 0.02, b + 0.02, 0.045, PALE);
    if (door) arch(0, -d / 2 - 0.012, 0, door, h * 0.72, LAMP, 1);
  };
  const cross = (k, w = [0.42, 0.29, 0.18]) => {
    box(0, 0, -0.2, 0.075 * k, 0.065 * k, k + 0.2, w);
    box(0, 0, 0.68 * k, 0.56 * k, 0.06 * k, 0.075 * k, w);
  };
  const column = (x, y, h, r = 0.04) => {
    box(x, y, -0.1, r * 3, r * 3, 0.14, PALE);
    rod([x, y, 0.04], [x, y, h], r, r * 0.86, PALE, 12);
    box(x, y, h, r * 2.9, r * 2.9, 0.045, PALE);
  };
  const boat = () => {
    const rib = (t) => [(t - 0.5) * 1.05, 0.17 * Math.sin(Math.PI * Math.min(0.97, Math.max(0.03, t))) ** 0.6, 0.13 + 0.17 * Math.abs(2 * t - 1) ** 2.6];
    for (let i = 0; i < 12; i++) {
      const [x, y, z] = rib(i / 12), [X2, y2, z2] = rib((i + 1) / 12);
      for (const f of [-1, 1]) face([[x * 0.86, y * 0.35 * f, -0.05], [X2 * 0.86, y2 * 0.35 * f, -0.05], [X2, y2 * f, z2], [x, y * f, z]], WOOD);
      face([[x, -y, z - 0.05], [X2, -y2, z2 - 0.05], [X2, y2, z2 - 0.05], [x, y, z - 0.05]], [0.33, 0.23, 0.14]);
    }
    rod([0.02, 0, 0], [0.02, 0, 0.98], 0.016, 0.011, WOOD, 7);
    rod([-0.36, -0.03, 0.8], [0.4, -0.03, 0.95], 0.012, 0.012, WOOD, 6);
    for (let i = 0; i < 6; i++) {
      const e = (k, z) => { const u = k / 6; return [-0.34 + u * 0.72, -0.04 - Math.sin(u * Math.PI) * 0.12 * (1 - z), z ? 0.8 + u * 0.15 : 0.28 + u * 0.05]; }, m = (k) => add(add(e(k, 0), e(k, 1)).map((v) => v / 2), [0, -0.07, 0]);
      face([e(i, 0), e(i + 1, 0), m(i + 1), m(i)], SAIL);
      face([m(i), m(i + 1), e(i + 1, 1), e(i, 1)], SAIL);
    }
  };
  const tower = (x, y, h, w = 0.2) => {
    box(x, y, -0.4, w, w, h + 0.4, STONE, 0, 0.94);
    for (const i of [-1, 0, 1]) for (const j of [-1, 1]) {
      box(x + i * w * 0.36, y + j * w * 0.4, h, w * 0.2, w * 0.14, 0.055, PALE);
      box(x + j * w * 0.4, y + i * w * 0.36, h, w * 0.14, w * 0.2, 0.055, PALE);
    }
  };
  ({
    // the houses by the sea, and the door the whole city came to
    door() {
      at(0, 0, 0.2, () => house(0.62, 0.5, 0.42, 0.24));
      at(-0.62, 0.3, 0.1, () => house(0.5, 0.42, 0.33, 0));
      at(0.58, 0.42, -0.15, () => house(0.46, 0.46, 0.5, 0.1));
      at(0.1, 0.75, 0, () => house(0.6, 0.4, 0.5, 0));
      at(0.75, -0.2, 0, () => palm(0.85));
    },
    // the gate of the city, with one lamp still burning above the wall
    gate() {
      at(0, 0, 0, () => {
        box(-0.72, 0.05, -0.4, 0.95, 0.13, 0.78, STONE);
        box(0.72, 0.05, -0.4, 0.95, 0.13, 0.78, STONE);
        for (let i = 0; i < 7; i++) for (const f of [-1, 1]) box(f * (0.36 + i * 0.135), 0.05, 0.38, 0.07, 0.13, 0.06, PALE);
        tower(-0.22, 0, 0.62);
        tower(0.22, 0, 0.62);
        box(0, 0.05, 0.36, 0.3, 0.15, 0.2, STONE);
        box(0, 0.05, -0.4, 0.3, 0.1, 0.8, STONE);
        arch(0, -0.02, 0, 0.2, 0.33, DARK);
        tower(1.2, 0.05, 0.55, 0.24);
        tower(-1.2, 0.05, 0.5, 0.24);
        box(0.62, 0.45, -0.3, 0.42, 0.36, 1.0, PALE);
        arch(0.62, 0.26, 0.48, 0.09, 0.15, LAMP, 1.3);
        box(-0.55, 0.5, -0.3, 0.5, 0.4, 0.82, STONE);
        box(0.05, 0.75, -0.3, 0.55, 0.4, 0.95, STONE);
      });
    },
    // one old tree and a rock, where He prayed all night
    tree() {
      at(0, 0, 0, () => olive(1.5));
      at(-0.62, -0.1, 0.3, () => { blob(0, 0, 0.02, 0.27, 0.2, 0.16, ROCK, 0.09, true, 8); blob(0.27, 0.1, 0, 0.16, 0.14, 0.1, ROCK, 0.09, true, 7); });
    },
    // the prison, with its doors open and its pillars shaken
    prison() {
      at(0, 0, 0.12, () => {
        box(0, 0, -0.4, 1.0, 0.6, 0.86, STONE);
        box(0, 0, 0.46, 1.06, 0.66, 0.05, PALE);
        arch(-0.1, -0.312, 0, 0.24, 0.34, LAMP, 1);
        face([[0.03, -0.31, 0], [0.17, -0.5, 0], [0.17, -0.5, 0.3], [0.03, -0.31, 0.3]], WOOD);
        for (const x of [-0.36, 0.33]) {
          box(x, -0.3, 0.24, 0.15, 0.03, 0.12, LAMP, 0.8);
          for (const i of [-1, 0, 1]) rod([x + i * 0.045, -0.325, 0.23], [x + i * 0.045, -0.325, 0.37], 0.007, 0.007, DARK, 5);
        }
      });
      at(0.82, -0.05, 0, () => column(0, 0, 0.72));
      at(1.08, 0.05, 0, () => column(0, 0, 0.4));
      at(0.95, -0.35, 0.5, () => rod([-0.22, 0, 0.04], [0.2, 0, 0.04], 0.042, 0.038, PALE, 12));
    },
    boat() { at(0, 0, 0.3, boat); },
    // a flat-topped thorn tree among bare rocks
    alone() {
      at(0.1, 0, 0, () => {
        rod([0, 0, -0.1], [-0.05, 0, 0.36], 0.035, 0.026, WOOD, 8);
        for (const [x, y, z] of [[-0.34, 0, 0.66], [0.3, 0.05, 0.7], [0, -0.12, 0.7]]) rod([-0.05, 0, 0.34], [x, y, z], 0.02, 0.01, WOOD, 6);
        for (const [x, y, z, r] of [[-0.32, 0, 0.7, 0.3], [0.28, 0.05, 0.74, 0.32], [0, -0.1, 0.78, 0.3]]) blob(x, y, z, r, r * 0.8, 0.07, LEAF, 0.09);
      });
      at(-0.72, 0.1, 0, () => { blob(0, 0, 0.05, 0.24, 0.22, 0.34, ROCK, 0.09, true, 8); blob(0.26, -0.08, 0, 0.2, 0.17, 0.15, ROCK, 0.09, true, 7); });
      at(0.72, 0.15, 0, () => blob(0, 0, 0, 0.26, 0.2, 0.2, ROCK, 0.09, true, 8));
    },
    // the garden, and the tomb with its stone rolled away
    garden() {
      at(0, 0.12, 0, () => {
        blob(0, 0.2, 0.08, 0.72, 0.42, 0.55, ROCK, 0.05, true, 14);
        blob(-0.55, 0.25, 0, 0.42, 0.32, 0.36, ROCK, 0.07, true, 9);
        blob(0.62, 0.3, 0, 0.42, 0.32, 0.42, ROCK, 0.07, true, 9);
        box(0, -0.12, -0.3, 0.56, 0.3, 0.7, PALE, 0, 0.93);
        arch(0, -0.285, 0, 0.23, 0.31, LAMP, 1.5);
        rod([0.27, -0.33, 0.15], [0.27, -0.4, 0.15], 0.17, 0.17, STONE, 22);
      });
      at(-0.8, -0.2, 0, () => olive(0.95));
      at(1.05, -0.02, 1, () => olive(0.85));
      at(0.8, 0.45, 0, () => cypress(1.05));
      at(-1.12, 0.25, 0, () => cypress(0.95));
      for (const [x, y] of [[-0.42, -0.35], [0.55, -0.42], [0.72, -0.3], [-0.3, -0.45]]) at(x, y, 0, () => blob(0, 0, 0.02, 0.09, 0.07, 0.06, LEAF, 0.12));
    },
    // the house with the upper room, and its windows full of light
    upper() {
      at(0, 0, -0.15, () => {
        box(0, 0, -0.4, 0.95, 0.62, 0.76, STONE);
        box(0.08, 0.04, 0.36, 0.72, 0.5, 0.4, PALE);
        box(0.08, 0.04, 0.76, 0.78, 0.56, 0.045, STONE);
        for (const x of [-0.14, 0.08, 0.3]) arch(x, -0.222, 0.44, 0.12, 0.24, LAMP, 1.6);
        arch(0.18, -0.322, 0, 0.17, 0.27, DARK);
        for (let i = 0; i < 7; i++) box(-0.42 + i * 0.075, -0.38, -0.3, 0.08, 0.14, 0.35 + i * 0.05, STONE);
      });
      at(-0.8, 0.35, 0.1, () => house(0.5, 0.45, 0.4, 0));
      at(0.85, 0.35, 0, () => house(0.5, 0.45, 0.48, 0.09));
      at(0.86, -0.18, 0, () => cypress(0.8));
    },
    // Jacob's well
    well() {
      at(0, 0, 0.15, () => {
        rod([0, 0, -0.3], [0, 0, 0.05], 0.5, 0.5, STONE, 24);
        rod([0, 0, 0.05], [0, 0, 0.27], 0.29, 0.29, PALE, 24);
        rod([0, 0, 0.27], [0, 0, 0.272], 0.21, 0.21, DARK, 24);
        for (const f of [-1, 1]) rod([f * 0.33, 0, 0], [f * 0.27, 0, 0.82], 0.028, 0.022, WOOD, 7);
        rod([-0.38, 0, 0.78], [0.38, 0, 0.78], 0.026, 0.026, WOOD, 8);
        rod([0.03, 0, 0.78], [0.03, 0, 0.44], 0.007, 0.007, CLOTH, 5);
        rod([0.03, 0, 0.34], [0.03, 0, 0.45], 0.045, 0.06, WOOD, 9);
        rod([-0.45, -0.3, 0.05], [-0.45, -0.3, 0.17], 0.05, 0.085, CLAY, 10);
        rod([-0.45, -0.3, 0.17], [-0.45, -0.3, 0.26], 0.085, 0.035, CLAY, 10);
      });
      at(0.95, 0.35, 0, () => olive(1));
    },
    // three crosses on a bare rock
    cross() {
      at(0, 0.05, 0, () => blob(0, 0, -0.12, 0.95, 0.5, 0.3, ROCK, 0.05, true, 14));
      at(0, 0, 0, () => cross(1.25), 0.12);
      at(-0.62, 0.16, 0.14, () => cross(0.86), 0.03);
      at(0.62, 0.16, -0.14, () => cross(0.86), 0.03);
    },
    // a shelter under palms, where they stayed with Him that day
    shelter() {
      at(0, 0, 0.1, () => {
        for (const x of [-0.38, 0.38]) for (const y of [-0.24, 0.24]) rod([x, y, -0.2], [x, y, 0.4], 0.02, 0.018, WOOD, 6);
        face([[-0.46, -0.32, 0.36], [0.46, -0.32, 0.36], [0.46, 0, 0.52], [-0.46, 0, 0.52]], CLOTH);
        face([[-0.46, 0, 0.52], [0.46, 0, 0.52], [0.46, 0.32, 0.36], [-0.46, 0.32, 0.36]], CLOTH);
        face([[-0.38, 0.24, 0], [0.38, 0.24, 0], [0.38, 0.24, 0.42], [-0.38, 0.24, 0.42]], CLOTH);
        blob(0, -0.02, 0.05, 0.05, 0.05, 0.05, LAMP, 0, false, 8);
      });
      at(-0.72, 0.1, 0, () => palm(1.15, 0.14));
      at(0.7, 0.2, 2.6, () => palm(1.25, 0.12));
      at(0.95, -0.05, 0.5, () => palm(0.9, 0.16));
      for (let i = 0; i < 9; i++) at(-0.9 + i * 0.06, -0.45 + (i % 3) * 0.05, 0, () => rod([0, 0, -0.05], [0.03, 0, 0.2 + (i % 4) * 0.04], 0.008, 0.004, LEAF, 4));
    },
    // the house at Emmaus, with the table set
    table() {
      at(0, 0.25, 0, () => { house(0.85, 0.5, 0.46, 0); arch(0, -0.262, 0, 0.3, 0.36, LAMP, 1.1); });
      at(0, -0.22, 0, () => {
        for (const x of [-0.5, 0.5]) rod([x, -0.2, -0.2], [x, -0.2, 0.5], 0.02, 0.018, WOOD, 6);
        for (let i = 0; i < 7; i++) rod([-0.54 + i * 0.18, -0.26, 0.5], [-0.54 + i * 0.18, 0.24, 0.5], 0.012, 0.012, WOOD, 5);
        rod([-0.56, -0.2, 0.485], [0.56, -0.2, 0.485], 0.016, 0.016, WOOD, 6);
        for (const [x, y] of [[-0.42, -0.1], [-0.2, 0.08], [0.1, -0.05], [0.4, 0.05]]) blob(x, y, 0.54, 0.15, 0.13, 0.045, LEAF, 0.12);
        box(0, -0.08, 0.13, 0.46, 0.2, 0.03, WOOD);
        for (const x of [-0.18, 0.18]) box(x, -0.08, -0.1, 0.03, 0.14, 0.24, WOOD);
        blob(0.02, -0.08, 0.18, 0.055, 0.045, 0.028, GOLD, 0, false, 9);
      });
      at(0.95, 0.35, 0, () => cypress(1));
      at(-0.95, 0.3, 0, () => olive(0.95));
    },
    // the cliff at Caesarea Philippi, with its cave
    cliff() {
      at(0, 0.3, 0, () => {
        const PLAIN = [0.6, 0.52, 0.39];
        blob(0, 0.32, -0.35, 1.45, 0.66, 1.3, PLAIN, 0.03, false, 26);
        blob(-0.72, 0.02, -0.5, 0.55, 0.42, 1.12, PLAIN, 0.035, false, 20);
        blob(0.76, 0.04, -0.5, 0.58, 0.42, 1.2, PLAIN, 0.035, false, 20);
        box(0, -0.05, -1.3, 1.25, 0.7, 1.88, PLAIN, 0, 0.84);
        arch(-0.22, -0.405, -0.1, 0.46, 0.56, DARK);
        for (const x of [0.2, 0.4]) arch(x, -0.405, 0.12, 0.11, 0.22, DARK);
      });
      at(-0.95, -0.4, 0, () => olive(0.8));
    },
    // the house at the end of the road home
    home() {
      at(0, 0.1, 0.12, () => house(0.8, 0.55, 0.46, 0.27));
      at(0.7, 0.4, 0, () => house(0.5, 0.45, 0.36, 0));
      at(-0.8, 0.2, 0, () => olive(1.15));
      for (let i = 0; i < 6; i++) at(-0.55 + i * 0.13 - (i > 2 ? -0.35 : 0.2), -0.45, 0, () => blob(0, 0, 0, 0.09, 0.06, 0.07, ROCK, 0.09, true, 6));
    },
    // a street of pillars
    street() {
      at(0, 0, 0.35, () => {
        for (let i = 0; i < 5; i++) for (const y of [-0.3, 0.3]) column(-0.8 + i * 0.4, y, 0.66);
        for (const y of [-0.3, 0.3]) box(0, y, 0.7, 1.76, 0.13, 0.09, PALE);
        for (let i = 0; i < 5; i++) blob(-0.8 + i * 0.4, 0, 0.05, 0.028, 0.028, 0.04, LAMP, 0, false, 7);
      });
      at(-0.7, 0.75, 0, () => house(0.6, 0.45, 0.45, 0.14));
    },
    // the tentmakers' tent, beside the pillars of Corinth
    tent() {
      at(-0.15, -0.05, 0.25, () => {
        for (const f of [-1, 1]) face([[-0.5, 0.36 * f, -0.02], [0.5, 0.36 * f, -0.02], [0.42, 0, 0.56], [-0.42, 0, 0.56]], CLOTH);
        face([[0.5, -0.36, -0.02], [0.5, 0.36, -0.02], [0.42, 0, 0.56]], CLOTH);
        face([[-0.47, -0.2, 0], [-0.47, 0.2, 0], [-0.42, 0, 0.5]], LAMP, 0.5);
        for (const x of [-0.44, 0.44]) rod([x, 0, -0.1], [x, 0, 0.62], 0.014, 0.012, WOOD, 6);
      });
      at(0.75, 0.4, 0, () => { for (const x of [-0.3, 0, 0.3]) column(x, 0, 0.82, 0.05); box(0, 0, 0.86, 0.78, 0.15, 0.1, PALE); });
    },
    // the City: a wall with its gates open, and light within
    city() {
      at(0, 0.3, 0, () => {
        const DAY = [1, 0.9, 0.7];
        box(0, 0, -0.8, 2.3, 0.2, 1.2, PALE, 0.12);
        for (const x of [-0.72, 0, 0.72]) {
          box(x, -0.04, -0.8, 0.42, 0.22, 1.27, PALE, 0.16);
          arch(x, -0.155, 0, 0.24, 0.4, DAY, 1.6);
        }
for (let i = 0; i < 22; i++) {
          const x = -1.02 + (i % 11) * 0.204, y = i < 11 ? 0.34 : 0.62, h = (i < 11 ? 0.56 : 0.7) + ((i * 7) % 5) * 0.045;
          box(x, y, -0.4, 0.19, 0.22, h + 0.4, i % 3 ? [0.8, 0.7, 0.52] : [0.88, 0.74, 0.5], 0.22);
          if (i % 2) arch(x, y - 0.115, h - 0.13, 0.05, 0.09, DAY, 1.6);
        }
      });
    },
  })[name]();
  return new Float32Array(out);
}
