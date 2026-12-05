export interface DrawCase {
  data_seed: number;
  change: string;
  steps: number[];
  control: number[];
  unit_norm: number[];
}

const NS = "http://www.w3.org/2000/svg";
// One fixed y range for every draw, so switching draws compares like with like.
const Y_MIN = 0.5;
const Y_MAX = 0.73;
const Y_TICKS: [number, string][] = [[0.5, "0.50"], [0.6, "0.60"], [0.7, "0.70"]];
const X_TICKS: [number, string][] = [[0, "0"], [10000, "10,000"], [20000, "20,000"], [30000, "30,000"]];

function el(name: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function peakIndex(values: number[], upto: number): number {
  let p = 0;
  for (let i = 1; i <= upto; i++) if (values[i] > values[p]) p = i;
  return p;
}

// Draws both traces up to index `upto`; sizes follow the root font size so enlarged text stays legible.
export function drawChart(host: HTMLElement, c: DrawCase, upto: number, rem: number, labelledBy: string): void {
  const width = Math.max(host.clientWidth, 17 * rem);
  const height = Math.round(Math.max(15 * rem, Math.min(width * 0.5, 24 * rem)));
  const m = { l: 3.25 * rem, r: 2.25 * rem, t: 1.75 * rem, b: 3.25 * rem };
  const pw = width - m.l - m.r;
  const ph = height - m.t - m.b;
  const last = c.steps.length - 1;
  const xMax = c.steps[last];
  const x = (s: number) => m.l + (s / xMax) * pw;
  const y = (v: number) => m.t + (1 - (Math.min(Y_MAX, Math.max(Y_MIN, v)) - Y_MIN) / (Y_MAX - Y_MIN)) * ph;
  const fs = 0.8125 * rem;

  const svg = el("svg", { width, height, viewBox: `0 0 ${width} ${height}`, role: "img", "aria-labelledby": labelledBy });
  for (const [v, label] of Y_TICKS) {
    svg.append(el("line", { class: "gridline", x1: m.l, x2: m.l + pw, y1: y(v), y2: y(v) }));
    svg.append(el("text", { x: m.l - 0.5 * rem, y: y(v), "text-anchor": "end", "dominant-baseline": "middle", "font-size": fs }, label));
  }
  for (const [s, label] of X_TICKS) {
    svg.append(el("text", { x: x(s), y: m.t + ph + 1.25 * rem, "text-anchor": s === 0 ? "start" : "middle", "font-size": fs }, label));
  }
  svg.append(el("text", { class: "axis-title", x: 0, y: m.t - 0.75 * rem, "font-size": fs }, "GT-MCC"));
  svg.append(el("text", { class: "axis-title", x: m.l + pw / 2, y: height - 0.5 * rem, "text-anchor": "middle", "font-size": fs }, "Training step"));

  const end = Math.max(0, Math.min(upto, last));
  const headX = x(c.steps[end]);
  const arms: [keyof Pick<DrawCase, "control" | "unit_norm">, string, number][] = [
    ["control", "control", 0.75],
    ["unit_norm", "unit", 1.5],
  ];
  for (const [key, cls, offset] of arms) {
    const values = c[key];
    let d = "";
    for (let i = 0; i <= end; i++) d += `${i === 0 ? "M" : "L"}${x(c.steps[i]).toFixed(1)} ${y(values[i]).toFixed(1)}`;
    svg.append(el("path", { class: `trace ${cls}`, d }));
    const p = peakIndex(values, end);
    const bx = headX + offset * rem;
    const yPeak = y(values[p]);
    const yNow = y(values[end]);
    svg.append(el("line", { class: `guide ${cls}`, x1: x(c.steps[p]), x2: bx, y1: yPeak, y2: yPeak }));
    svg.append(el("circle", { class: `peak ${cls}`, cx: x(c.steps[p]), cy: yPeak, r: 3.5 }));
    svg.append(el("path", { class: `bracket ${cls}`, d: `M${bx - 4} ${yPeak}H${bx}V${yNow}H${bx - 4}` }));
  }
  host.replaceChildren(svg);
}
