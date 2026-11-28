// ---------- Setup ----------
const $ = (id) => document.getElementById(id);
const START = Date.UTC(2023, 0, 1), DAY_MS = 864e5, LAST_DAY = 364;
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const WEEK = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const state = { items: new Set(), loc: "All", pay: "All", from: 0, to: LAST_DAY };

const money = (n) => "$" + Math.round(n).toLocaleString("en-US");
const dayToDate = (d) => new Date(START + d * DAY_MS);
const dateToDay = (s) => Math.round((Date.parse(s) - START) / DAY_MS);
const dateActive = () => state.from > 0 || state.to < LAST_DAY;
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ---------- Filtering ----------
// `skip` lets a chart ignore its own filter, so the other bars stay visible while one is selected.
function get(skip) {
  return DATA.rows.filter((r) =>
    (skip === "items" || !state.items.size || state.items.has(r[0])) &&
    (skip === "loc" || state.loc === "All" || DATA.locs[r[5]] === state.loc) &&
    (skip === "pay" || state.pay === "All" || DATA.pays[r[4]] === state.pay) &&
    (r[6] < 0 ? !dateActive() : r[6] >= state.from && r[6] <= state.to));
}
const sold = (rows) => rows.filter((r) => r[3] !== null);
const revenue = (rows) => rows.reduce((s, r) => s + r[3], 0);
const ALL_SALES = sold(DATA.rows), ALL_REV = revenue(ALL_SALES);

function groupRevenue(rows, idx, names) {
  const m = new Map();
  rows.forEach((r) => m.set(r[idx], (m.get(r[idx]) || 0) + r[3]));
  return [...m].map(([i, v]) => ({ i, label: names[i], v })).sort((a, b) => b.v - a.v);
}
function dailyRevenue(rows) {
  const m = new Map();
  rows.filter((r) => r[6] >= 0).forEach((r) => m.set(r[6], (m.get(r[6]) || 0) + r[3]));
  return m;
}
const mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0);

// ---------- SVG charts ----------
function hbars(el, rows, selected, onClick, W = 520) {
  const L = 100, R = 110, max = Math.max(...rows.map((r) => r.v), 1);
  el.className = selected.size ? "has-sel" : "";
  el.innerHTML = `<svg viewBox="0 0 ${W} ${rows.length * 30 + 6}" role="img">` + rows.map((r, k) => {
    const y = k * 30 + 4, w = (W - L - R) * r.v / max;
    return `<g class="bar ${selected.has(r.i) ? "on" : ""}" data-i="${r.i}"><title>${esc(r.label)}: ${money(r.v)}</title>
      <text x="${L - 8}" y="${y + 17}" text-anchor="end">${esc(r.label)}</text>
      <rect x="${L}" y="${y + 3}" width="${Math.max(w, 1)}" height="20" rx="4"/>
      <text class="val" x="${L + w + 6}" y="${y + 17}">${money(r.v)} · ${(100 * r.v / (rows.reduce((s, q) => s + q.v, 0) || 1)).toFixed(1)}%</text></g>`;
  }).join("") + "</svg>";
  el.querySelectorAll(".bar").forEach((g) => (g.onclick = () => onClick(+g.dataset.i)));
}

function columns(el, labels, vals, fmt) {
  const W = 520, H = 230, T = 22, B = 28, n = vals.length, bw = (W / n) * 0.62, max = Math.max(...vals, 1) * 1.15;
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img"><line x1="0" x2="${W}" y1="${H - B}" y2="${H - B}" stroke="#dde0f0"/>` + vals.map((v, i) => {
    const h = (H - B - T) * v / max, x = (W / n) * i + ((W / n) - bw) / 2;
    return `<g class="col"><title>${esc(labels[i])}: ${fmt(v)}</title><rect x="${x}" y="${H - B - h}" width="${bw}" height="${h}" rx="3"/>
      <text class="val" x="${x + bw / 2}" y="${H - B - h - 5}" text-anchor="middle" font-size="${n > 9 ? 9 : 12}">${fmt(v)}</text>
      <text class="ax" x="${x + bw / 2}" y="${H - 9}" text-anchor="middle" font-size="${n > 9 ? 10 : 12}">${esc(labels[i])}</text></g>`;
  }).join("") + "</svg>";
}

function lineChart(el, labels, vals) {
  const W = 760, H = 250, T = 26, B = 28, P = 30, max = Math.max(...vals, 1) * 1.2;
  const pts = vals.map((v, i) => [P + (W - 2 * P) * i / (vals.length - 1), H - B - (H - B - T) * v / max]);
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img"><line x1="0" x2="${W}" y1="${H - B}" y2="${H - B}" stroke="#dde0f0"/>
    <path class="line" d="${pts.map((p, i) => (i ? "L" : "M") + p[0] + " " + p[1]).join(" ")}"/>` + pts.map((p, i) =>
    `<g><title>${labels[i]}: ${money(vals[i])} per day</title><circle class="dot" cx="${p[0]}" cy="${p[1]}" r="4.5"/>
     <text class="val" x="${p[0]}" y="${p[1] - 10}" text-anchor="middle">${money(vals[i])}</text>
     <text class="ax" x="${p[0]}" y="${H - 9}" text-anchor="middle">${labels[i]}</text></g>`).join("") + "</svg>";
}

// ---------- Render ----------
function render() {
  const rows = get(), sales = sold(rows), rev = revenue(sales), n = sales.length;
  const units = rows.reduce((s, r) => s + (r[1] || 0), 0);
  const known = groupRevenue(sales.filter((r) => DATA.items[r[0]] !== "Unknown"), 0, DATA.items);
  const kpis = [
    ["Revenue", money(rev), `${(100 * rev / ALL_REV).toFixed(1)}% of all sales`],
    ["Orders", n.toLocaleString("en-US"), `of ${ALL_SALES.length.toLocaleString("en-US")} total`],
    ["Avg order value", n ? "$" + (rev / n).toFixed(2) : "n/a", `overall $${(ALL_REV / ALL_SALES.length).toFixed(2)}`],
    ["Units sold", units.toLocaleString("en-US"), "items across all orders"],
    ["Top item", known[0] ? known[0].label : "n/a", known[0] ? `${(100 * known[0].v / rev).toFixed(1)}% of revenue` : "no data"],
  ];
  $("kpis").innerHTML = kpis.map(([a, b, c]) => `<div class="kpi"><span>${a}</span><b>${esc(b)}</b><small>${c}</small></div>`).join("");

  hbars($("c-item"), groupRevenue(sold(get("items")), 0, DATA.items), state.items, (i) => {
    state.items.has(i) ? state.items.delete(i) : state.items.add(i); render();
  });
  const pick = (key, idx, names, chart) => {
    const sel = new Set(state[key] === "All" ? [] : [names.indexOf(state[key])]);
    hbars($(chart), groupRevenue(sold(get(key)).filter((r) => names[r[idx]] !== "Unknown"), idx, names), sel, (i) => {
      state[key] = state[key] === names[i] ? "All" : names[i]; syncControls(); render();
    }, 380);
  };
  pick("loc", 5, DATA.locs, "c-loc"); pick("pay", 4, DATA.pays, "c-pay");

  const daily = dailyRevenue(sales), byMonth = Array.from({ length: 12 }, () => []), byDay = Array.from({ length: 7 }, () => []);
  daily.forEach((v, d) => { const dt = dayToDate(d); byMonth[dt.getUTCMonth()].push(v); byDay[(dt.getUTCDay() + 6) % 7].push(v); });
  lineChart($("c-month"), MONTHS, byMonth.map(mean));
  columns($("c-day"), WEEK, byDay.map(mean), money);

  const counts = new Map();
  sales.forEach((r) => counts.set(r[3], (counts.get(r[3]) || 0) + 1));
  const vals = [...counts.keys()].sort((a, b) => a - b);
  columns($("c-val"), vals.map((v) => "$" + v), vals.map((v) => counts.get(v)), (v) => v.toLocaleString("en-US"));

  const pct = (names, idx) => (rows.length ? 100 * rows.filter((r) => names[r[idx]] === "Unknown").length / rows.length : 0);
  $("quality").textContent = `Data quality: in this selection ${pct(DATA.locs, 5).toFixed(0)}% of orders have an unknown location and ${pct(DATA.pays, 4).toFixed(0)}% an unknown payment method, so treat those splits as indicative.`;
  document.querySelectorAll("#chips button").forEach((b) => b.classList.toggle("on", state.items.has(+b.dataset.i)));
}

// ---------- Controls ----------
function syncControls() { $("loc").value = state.loc; $("pay").value = state.pay; }
function setup() {
  $("total-rows").textContent = DATA.rows.length.toLocaleString("en-US");
  const opts = (names) => ["All", ...names].map((x) => `<option>${esc(x)}</option>`).join("");
  $("loc").innerHTML = opts(DATA.locs); $("pay").innerHTML = opts(DATA.pays);
  $("chips").innerHTML = DATA.items.map((x, i) => `<button data-i="${i}">${esc(x)}</button>`).join("");
  $("chips").onclick = (e) => {
    if (!e.target.dataset.i) return;
    const i = +e.target.dataset.i; state.items.has(i) ? state.items.delete(i) : state.items.add(i); render();
  };
  $("loc").onchange = (e) => { state.loc = e.target.value; render(); };
  $("pay").onchange = (e) => { state.pay = e.target.value; render(); };
  $("from").onchange = (e) => { state.from = e.target.value ? Math.max(0, dateToDay(e.target.value)) : 0; render(); };
  $("to").onchange = (e) => { state.to = e.target.value ? Math.min(LAST_DAY, dateToDay(e.target.value)) : LAST_DAY; render(); };
  $("reset").onclick = () => {
    Object.assign(state, { items: new Set(), loc: "All", pay: "All", from: 0, to: LAST_DAY });
    $("from").value = "2023-01-01"; $("to").value = "2023-12-31"; syncControls(); render();
  };
  $("dl").onclick = () => {
    const head = "item,quantity,price_per_unit,total_spent,payment_method,location,transaction_date";
    const body = get().map((r) => [DATA.items[r[0]], r[1] ?? "", r[2] ?? "", r[3] ?? "", DATA.pays[r[4]], DATA.locs[r[5]],
      r[6] < 0 ? "" : dayToDate(r[6]).toISOString().slice(0, 10)].join(","));
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([[head, ...body].join("\n")], { type: "text/csv" }));
    a.download = "filtered_cafe_sales.csv"; a.click(); URL.revokeObjectURL(a.href);
  };
  render();
}
setup();
