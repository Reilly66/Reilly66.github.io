// Hess–Smith panel method in the browser: a JavaScript port of the Python solver
// in the airfoil-panel-method project. Clockwise nodes, unit chord, V_inf = 1.
function naca4(code, n) {
  const m = +code[0] / 100, p = +code[1] / 10, t = +code.slice(2) / 100, up = [], lo = [];
  for (let i = 0; i <= n / 2; i++) {
    const x = 0.5 * (1 - Math.cos((2 * Math.PI * i) / n));
    const yt = 5 * t * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4);
    let yc = 0, s = 0;
    if (m && p) {
      const k = x < p ? m / p ** 2 : m / (1 - p) ** 2;
      yc = x < p ? k * (2 * p * x - x * x) : k * (1 - 2 * p + 2 * p * x - x * x);
      s = 2 * k * (p - x);
    }
    const a = Math.atan(s);
    up.push([x - yt * Math.sin(a), yc + yt * Math.cos(a)]);
    lo.push([x + yt * Math.sin(a), yc - yt * Math.cos(a)]);
  }
  const nodes = lo.reverse().concat(up.slice(1));
  nodes[0] = [1, 0];
  nodes[nodes.length - 1] = [1, 0];
  return nodes;
}

function makePanels(nodes) {
  return nodes.slice(1).map((b, i) => {
    const a = nodes[i], dx = b[0] - a[0], dy = b[1] - a[1], s = Math.hypot(dx, dy);
    return { ax: a[0], ay: a[1], mx: (a[0] + b[0]) / 2, my: (a[1] + b[1]) / 2, s, tx: dx / s, ty: dy / s, nx: -dy / s, ny: dx / s };
  });
}

function PQ(q, px, py) {
  const rx = px - q.ax, ry = py - q.ay;
  const x = rx * q.tx + ry * q.ty, y = rx * q.nx + ry * q.ny;
  return [Math.log(Math.hypot(x, y) / Math.hypot(x - q.s, y)), Math.atan2(y, x - q.s) - Math.atan2(y, x)];
}

function gauss(M, b) {
  const n = b.length;
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    [b[c], b[p]] = [b[p], b[c]];
    for (let r = c + 1; r < n; r++) {
      const f = M[r][c] / M[c][c];
      if (!f) continue;
      for (let k = c; k < n; k++) M[r][k] -= f * M[c][k];
      b[r] -= f * b[c];
    }
  }
  for (let r = n - 1; r >= 0; r--) {
    for (let k = r + 1; k < n; k++) b[r] -= M[r][k] * b[k];
    b[r] /= M[r][r];
  }
  return b;
}

function solveFoil(nodes, alphaDeg) {
  const P = makePanels(nodes), n = P.length, a = (alphaDeg * Math.PI) / 180, vx = Math.cos(a), vy = Math.sin(a);
  const M = [], T = [], b = [];
  for (let i = 0; i < n; i++) {
    const row = [], t = [];
    let sa = 0, sb = 0;
    for (let j = 0; j < n; j++) {
      const [p, q] = i === j ? [0, Math.PI] : PQ(P[j], P[i].mx, P[i].my);
      const u = (p * P[j].tx + q * P[j].nx) / (2 * Math.PI), v = (p * P[j].ty + q * P[j].ny) / (2 * Math.PI);
      const A = u * P[i].nx + v * P[i].ny, B = u * P[i].tx + v * P[i].ty;
      row.push(A); t.push(B); sa += A; sb += B;
    }
    row.push(-sb); t.push(sa);
    M.push(row); T.push(t);
    b.push(-(P[i].nx * vx + P[i].ny * vy));
  }
  // Kutta condition: equal speed on the two trailing-edge panels
  M.push(T[0].map((x, k) => x + T[n - 1][k]));
  b.push(-((P[0].tx + P[n - 1].tx) * vx + (P[0].ty + P[n - 1].ty) * vy));
  const sol = gauss(M, b), g = sol[n];
  return { P, lam: sol, g, vx, vy, cl: 2 * g * P.reduce((s, q) => s + q.s, 0) };
}

function velocityAt(S, x, y) {
  let u = S.vx, v = S.vy;
  for (let j = 0; j < S.P.length; j++) {
    const q = S.P[j], [p, w] = PQ(q, x, y);
    const al = (S.lam[j] * p + S.g * w) / (2 * Math.PI), ac = (S.lam[j] * w - S.g * p) / (2 * Math.PI);
    u += al * q.tx + ac * q.nx;
    v += al * q.ty + ac * q.ny;
  }
  return [u, v];
}

if (typeof module !== "undefined") module.exports = { naca4, solveFoil, velocityAt };
else {
  const canvas = document.getElementById("flow"), slider = document.getElementById("alpha");
  const outA = document.getElementById("alpha-out"), outL = document.getElementById("cl-out");
  const nodes = naca4("2412", 80);
  let queued = false;

  function draw() {
    queued = false;
    const deg = +slider.value, S = solveFoil(nodes, deg), W = canvas.clientWidth, H = canvas.clientHeight;
    const dpr = Math.min(devicePixelRatio || 1, 2), c = canvas.getContext("2d");
    canvas.width = W * dpr; canvas.height = H * dpr;
    c.setTransform(dpr, 0, 0, dpr, 0, 0);
    // Turn the picture so the stream is horizontal and the foil pitches nose up
    const k = Math.min(W / 1.75, H / 0.95), ox = W / 2, oy = H * 0.52;
    const px = (x, y) => [ox + k * ((x - 0.5) * S.vx + y * S.vy), oy - k * (-(x - 0.5) * S.vy + y * S.vx)];
    const back = (X, Y) => { const a = (X - ox) / k, b = (oy - Y) / k; return [0.5 + a * S.vx - b * S.vy, a * S.vy + b * S.vx]; };
    const css = getComputedStyle(canvas), gap = H / 19;
    c.lineWidth = 1.5; c.lineJoin = "round"; c.strokeStyle = css.getPropertyValue("--line");
    for (let Y0 = -gap * 5.5; Y0 < H + gap * 6; Y0 += gap) {
      let [x, y] = back(-10, Y0);
      c.beginPath(); c.moveTo(-10, Y0);
      for (let i = 0; i < 400; i++) {
        const h = 9 / k;
        let [u, v] = velocityAt(S, x, y), m = Math.hypot(u, v) || 1;
        [u, v] = velocityAt(S, x + (h / 2) * (u / m), y + (h / 2) * (v / m)); m = Math.hypot(u, v) || 1;
        x += h * (u / m); y += h * (v / m);
        const [X, Y] = px(x, y);
        c.lineTo(X, Y);
        if (X > W + 10) break;
      }
      c.stroke();
    }
    c.beginPath();
    nodes.forEach((p, i) => c[i ? "lineTo" : "moveTo"](...px(p[0], p[1])));
    c.closePath(); c.fillStyle = css.getPropertyValue("--foil"); c.fill();
    outA.textContent = deg.toFixed(1).replace("-", "−") + "°";
    outL.textContent = S.cl.toFixed(2).replace("-", "−");
  }
  const ask = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
  slider.addEventListener("input", ask);
  new ResizeObserver(ask).observe(canvas);
}
