import "./base.css";
import "./styles.css";
import { loadData, type StudyData } from "./data";
import { drawChart, type DrawCase } from "./chart";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Claim { id: string; text: string; label: string; display_values: string[] }
interface Data extends StudyData { claims: Claim[]; verdict: string; cases: DrawCase[] }

const PREFS_KEY = "decoder-norm-bench";
const DEFAULT_SEED = 1002;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
let playback: Playback | undefined;

const esc = (s: string) => s.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]!);
// Keeps metric names such as GT-MCC on one line; the text itself is unchanged.
const nw = (html: string) => html.replace(/\b(GT-MCC|PW-MCC)\b/g, '<span class="nw">$1</span>');

function render(data: Data): void {
  const claim = (id: string): Claim => {
    const c = data.claims.find((x) => x.id === id);
    if (!c) throw new Error(`claim ${id} missing`);
    return c;
  };
  const v = (id: string, i: number) => esc(claim(id).display_values[i]);
  const claimBlock = (ids: string[]) => ids.map((id) => {
    const c = claim(id);
    return `<p class="claim">${esc(c.text)}<span class="evidence">Evidence: ${esc(c.label)}, claim ${esc(c.id)}</span></p>`;
  }).join("");
  const prefs = readPrefs(PREFS_KEY, { seed: DEFAULT_SEED });
  let current = data.cases.find((c) => c.data_seed === prefs.seed) ?? data.cases.find((c) => c.data_seed === DEFAULT_SEED) ?? data.cases[0];

  app.innerHTML = nw(`
  <section class="first">
    <div class="lead">
      <h1>Does decoder norm growth explain why Standard SAEs match the true features less consistently?</h1>
      <section class="result" aria-labelledby="paper-h">
        <h2 id="paper-h">What the paper reported, synthetic data in Figure ${v("C13", 5)}</h2>
        <p>Song, Muhamed and colleagues trained ${v("C2", 2)} copies each of a TopK and a Standard sparse autoencoder (SAE) on the same synthetic data and scored how well each recovered the true dictionary (GT-MCC). They report a final GT-MCC of <span class="pair">${v("C13", 3)}</span> for TopK against <span class="pair">${v("C13", 4)}</span> for Standard, which peaks at <span class="pair">${v("C15", 3)}</span> during training and then declines.</p>
      </section>
      <section class="result" aria-labelledby="ours-h">
        <h2 id="ours-h">What we measured, unit-norm decoder columns on ${v("C1", 1)} data draws</h2>
        <p class="second">We held the Standard SAE's decoder columns at unit norm and compared it with the released, unconstrained one on ${v("C1", 1)} fresh data draws at ${v("C13", 0)} samples, ${v("C2", 2)} training seeds each.</p>
        <p class="headline"><span class="num">${v("C1", 0)}</span><span class="label">mean change in final GT-MCC, unit-norm minus control</span></p>
        <p>${v("C1", 2)}% interval <span class="pair">${v("C1", 3)}</span> to <span class="pair">${v("C1", 4)}</span>; ${v("C2", 0)} of ${v("C2", 1)} draws went up. Under the rule sealed before the run, that is a tie, and the <span class="pair">${v("C3", 1)}</span> target was missed.</p>
        <p>Control result: the released Standard SAE ended at a mean final GT-MCC of <span class="pair">${v("C5", 0)}</span>, against <span class="pair">${v("C5", 1)}</span> with unit-norm columns. The drop from peak to final GT-MCC was about the same: <span class="pair">${v("C7", 0)}</span> in the control and <span class="pair">${v("C7", 1)}</span> with unit-norm columns.</p>
        <p class="to-bench"><a href="#bench">Inspect the ${v("C1", 1)} draws</a></p>
      </section>
    </div>
    <section id="bench" class="bench" aria-labelledby="bench-h">
      <h2 id="bench-h">Case bench: the extension, one data draw at a time</h2>
      <p class="setting">Standard SAE at ${v("C13", 0)} samples, dimensions ${v("C17", 1)} and ${v("C17", 2)}. Each trace is GT-MCC averaged over ${v("C2", 2)} training seeds.</p>
      <fieldset class="draws">
        <legend>Data seed, with its change in final GT-MCC (unit-norm minus control)</legend>
        <div class="draw-grid">
          ${data.cases.map((c) => `<label class="draw" for="draw-${c.data_seed}"><input type="radio" name="draw" id="draw-${c.data_seed}" value="${c.data_seed}"${c === current ? " checked" : ""}><span class="seed">${c.data_seed}</span><span class="chg">${esc(c.change)}</span></label>`).join("")}
        </div>
      </fieldset>
      <ul class="key">
        <li><span class="swatch control" aria-hidden="true"></span>Control: the released Standard SAE, decoder norms unconstrained</li>
        <li><span class="swatch unit" aria-hidden="true"></span>Unit-norm: decoder columns projected to norm ${v("C2", 0)} after each step</li>
      </ul>
      <figure class="chart">
        <div id="chart" class="scroll-region" role="region" aria-label="Training traces for the selected draw" tabindex="0"></div>
        <figcaption id="caption"></figcaption>
      </figure>
      <span class="rem-probe" aria-hidden="true"></span>
      <div class="bench-actions">
        <button id="play" class="secondary" type="button">Play training</button>
        <span id="playstate" aria-live="polite">Full traces shown</span>
        <button id="export" class="primary" type="button">Export this draw</button>
      </div>
    </section>
  </section>

  <section class="paper" aria-labelledby="paper-half">
    <h2 id="paper-half">The paper and how close we came</h2>
    <div class="stack-grid">
      <div>
        <h3>What the paper set out to do</h3>
        <p>The paper argues that interpretability work with sparse autoencoders should report run-to-run feature consistency next to reconstruction and sparsity: whether training runs that differ only in their seed learn the same features. It measures this as pairwise MCC (PW-MCC), the match between the dictionaries of two runs.</p>
        <p>To test the measure where the answer is known, it generates synthetic data from a random true dictionary with ${v("C9", 5)} active features per sample. It trains ${v("C2", 2)} TopK SAEs, which keep only the largest activations, and ${v("C2", 2)} Standard SAEs, which use an L1 sparsity penalty, on the same data. Each run is scored against the true dictionary (GT-MCC) and against the other runs of its type (PW-MCC).</p>
      </div>
      <div>
        <h3>Our reproduction of Figure ${v("C13", 5)}, one development draw at ${v("C13", 0)} samples</h3>
        ${claimBlock(["C13", "C14", "C15"])}
      </div>
    </div>
  </section>

  <section class="details" aria-labelledby="details-h">
    <h2 id="details-h">Details</h2>
    <details id="extension">
      <summary>Extension results, unit-norm decoder columns on ${v("C1", 1)} data draws</summary>
      <div>${claimBlock(["C1", "C2", "C3", "C4", "C5", "C8", "C6", "C7", "C9", "C10", "C16"])}</div>
    </details>
    <details id="methods">
      <summary>Methods: how the extension was set up and checked</summary>
      <div>
        <p>Each data draw makes a new random true dictionary and ${v("C13", 0)} samples. Both arms use the released training code path on the same draw with the same ${v("C2", 2)} training seeds, Adam with full batches for ${v("C6", 2)} steps and the release's L1 coefficient. The only change in the unit-norm arm is that every decoder column is projected back to norm ${v("C2", 0)} after each Adam step.</p>
        <p>The decision rule, the plus or minus ${v("C3", 0)} tie margin and the ${v("C3", 1)} target were sealed before the run. The primary measure is the paired change in final GT-MCC per draw, unit-norm arm minus control.</p>
        ${claimBlock(["C11", "C12"])}
      </div>
    </details>
    <details id="limits">
      <summary>Limits of both tests, and work not run</summary>
      <div>
        ${claimBlock(["C17", "C18"])}
        <p>The unit-norm arm kept the release's L1 coefficient. With columns held at norm ${v("C2", 0)}, that is a different effective penalty: final reconstruction loss rose from <span class="pair">${v("C9", 6)}</span> to <span class="pair">${v("C9", 7)}</span> and L0 fell from <span class="pair">${v("C9", 3)}</span> to <span class="pair">${v("C9", 4)}</span>, still above the ${v("C9", 5)} true active features. A tie at this one coefficient does not rule out a gain at a coefficient tuned for the constrained model.</p>
        <p>The paper's experiments on language-model activations use a Standard SAE whose L1 term is weighted by the decoder column norms. This test covers the synthetic setting only. Prior work was not searched, so nothing here claims novelty.</p>
      </div>
    </details>
    <details id="application">
      <summary>What the case bench does</summary>
      <div>
        <p>Pick one of the ${v("C1", 1)} data draws. The chart redraws both arms' GT-MCC traces from the saved run logs, with a bracket from each trace's peak to its final value. Play training replays the traces from the first logged step and stops at the end; it pauses when the tab is hidden and is replaced by the full traces when reduced motion is set.</p>
        <p>Export this draw downloads a JSON record with the draw's change, both traces, the claim ids it rests on, the package version and the sha256 of the data file. The checker in website/tools/check_export.py accepts the record only when every field matches the data file. The bench reads saved results only and trains nothing in the browser.</p>
      </div>
    </details>
    <details id="sources">
      <summary>Evidence labels, sources and licenses</summary>
      <div>
        <ul>
          <li>Clean rerun: the extension was trained again in a new directory and every numeric result matched.</li>
          <li>Separately implemented local validation: a validator written apart from the training code recomputed the results from the saved dictionaries.</li>
          <li>Actual local execution: run once on this laptop, without a rerun.</li>
          <li>Unrun: planned or possible, and not run.</li>
        </ul>
        <ul>
          <li>Paper: Song, Muhamed, Zheng, Kong, Tang, Diab, Smith and Zhang, "Mechanistic Interpretability Should Prioritize Feature Consistency in Sparse Autoencoders", ACL 2026. <a href="https://aclanthology.org/2026.acl-long.99.pdf">ACL Anthology PDF</a>; earlier version on <a href="https://arxiv.org/abs/2505.20254">arXiv</a> (CC BY 4.0).</li>
          <li>Code: the authors' <a href="https://github.com/xiangchensong/sae-feature-consistency">sae-feature-consistency repository</a> at commit 32da471c, Apache License 2.0. This study reimplemented the synthetic generator, both SAE types and the training loop from it.</li>
          <li>Site numbers: every result in the text comes from this study's claims.json. The chart is drawn from the saved logs of the first extension run, which the clean rerun matched exactly.</li>
        </ul>
      </div>
    </details>
  </section>`);

  const chartHost = app.querySelector<HTMLElement>("#chart")!;
  const caption = app.querySelector<HTMLElement>("#caption")!;
  const probe = app.querySelector<HTMLElement>(".rem-probe")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const steps = current.steps.length;
  let upto = steps - 1;

  const rem = () => probe.getBoundingClientRect().width || 16;
  const paint = () => drawChart(chartHost, current, upto, rem(), "caption");
  const describe = () => {
    caption.textContent = `Data seed ${current.data_seed}: final GT-MCC changed by ${current.change} with unit-norm columns (vermilion) against the released control (graphite). Each bracket runs from a trace's peak to its final value.`;
  };

  playback = new Playback(steps, 20, (i) => { upto = i; paint(); }, (s) => {
    playState.textContent = s === "playing" ? "Playing" : s === "paused" ? "Paused" : "Done";
    playBtn.textContent = s === "playing" ? "Pause" : "Play training";
  });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; if (reducedMotion.matches) { playback?.pause(); upto = steps - 1; paint(); } };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();

  playBtn.addEventListener("click", () => {
    if (!playback) return;
    if (playBtn.textContent === "Pause") { playback.pause(); return; }
    if (upto >= steps - 1) playback.jump(0);
    playback.play();
  });

  app.querySelectorAll<HTMLInputElement>("input[name=draw]").forEach((input) => input.addEventListener("change", () => {
    const next = data.cases.find((c) => String(c.data_seed) === input.value);
    if (!next) return;
    current = next;
    playback?.pause();
    upto = steps - 1;
    playState.textContent = "Full traces shown";
    writePrefs(PREFS_KEY, { seed: current.data_seed });
    describe();
    paint();
  }));

  app.querySelector("#export")!.addEventListener("click", () => {
    downloadJson(`draw-${current.data_seed}-unit-norm-vs-control.json`, {
      record: "one data draw of the unit-norm decoder extension, Standard SAE",
      evidence_label: claim("C2").label,
      case: { data_seed: current.data_seed, change: current.change, steps: current.steps, control: current.control, unit_norm: current.unit_norm },
    }, data, ["C1", "C2", "C3", "C7"]);
  });

  document.querySelectorAll<HTMLAnchorElement>("a[data-open]").forEach((a) => a.addEventListener("click", () => {
    const target = document.getElementById(a.dataset.open!);
    if (target instanceof HTMLDetailsElement) target.open = true;
  }));

  app.hidden = false;
  describe();
  paint();
  new ResizeObserver(() => paint()).observe(chartHost);
  new ResizeObserver(() => paint()).observe(probe);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
