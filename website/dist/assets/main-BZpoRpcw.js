(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const i of document.querySelectorAll('link[rel="modulepreload"]'))a(i);new MutationObserver(i=>{for(const n of i)if(n.type==="childList")for(const c of n.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&a(c)}).observe(document,{childList:!0,subtree:!0});function e(i){const n={};return i.integrity&&(n.integrity=i.integrity),i.referrerPolicy&&(n.referrerPolicy=i.referrerPolicy),i.crossOrigin==="use-credentials"?n.credentials="include":i.crossOrigin==="anonymous"?n.credentials="omit":n.credentials="same-origin",n}function a(i){if(i.ep)return;i.ep=!0;const n=e(i);fetch(i.href,n)}})();async function R(){const s=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!s.ok)throw new Error(`HTTP ${s.status}`);const t=await s.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}const U="http://www.w3.org/2000/svg",P=.5,O=.73,W=[[.5,"0.50"],[.6,"0.60"],[.7,"0.70"]],B=[[0,"0"],[1e4,"10,000"],[2e4,"20,000"],[3e4,"30,000"]];function f(s,t,e){const a=document.createElementNS(U,s);for(const[i,n]of Object.entries(t))a.setAttribute(i,String(n));return e!==void 0&&(a.textContent=e),a}function K(s,t){let e=0;for(let a=1;a<=t;a++)s[a]>s[e]&&(e=a);return e}function z(s,t,e,a,i){const n=Math.max(s.clientWidth,17*a),c=Math.round(Math.max(15*a,Math.min(n*.5,24*a))),d={l:3.25*a,r:2.25*a,t:1.75*a,b:3.25*a},$=n-d.l-d.r,C=c-d.t-d.b,S=t.steps.length-1,w=t.steps[S],p=o=>d.l+o/w*$,y=o=>d.t+(1-(Math.min(O,Math.max(P,o))-P)/(O-P))*C,u=.8125*a,h=f("svg",{width:n,height:c,viewBox:`0 0 ${n} ${c}`,role:"img","aria-labelledby":i});for(const[o,g]of W)h.append(f("line",{class:"gridline",x1:d.l,x2:d.l+$,y1:y(o),y2:y(o)})),h.append(f("text",{x:d.l-.5*a,y:y(o),"text-anchor":"end","dominant-baseline":"middle","font-size":u},g));for(const[o,g]of B)h.append(f("text",{x:p(o),y:d.t+C+1.25*a,"text-anchor":o===0?"start":"middle","font-size":u},g));h.append(f("text",{class:"axis-title",x:0,y:d.t-.75*a,"font-size":u},"GT-MCC")),h.append(f("text",{class:"axis-title",x:d.l+$/2,y:c-.5*a,"text-anchor":"middle","font-size":u},"Training step"));const b=Math.max(0,Math.min(e,S)),r=p(t.steps[b]),l=[["control","control",.75],["unit_norm","unit",1.5]];for(const[o,g,F]of l){const T=t[o];let j="";for(let M=0;M<=b;M++)j+=`${M===0?"M":"L"}${p(t.steps[M]).toFixed(1)} ${y(T[M]).toFixed(1)}`;h.append(f("path",{class:`trace ${g}`,d:j}));const _=K(T,b),A=r+F*a,k=y(T[_]),N=y(T[b]);h.append(f("line",{class:`guide ${g}`,x1:p(t.steps[_]),x2:A,y1:k,y2:k})),h.append(f("circle",{class:`peak ${g}`,cx:p(t.steps[_]),cy:k,r:3.5})),h.append(f("path",{class:`bracket ${g}`,d:`M${A-4} ${k}H${A}V${N}H${A-4}`}))}s.replaceChildren(h)}function H(s,t,e,a){const i={schema:1,package_version:e.package_version,data_sha256:e.data_sha256,claim_ids:a,exported_at:new Date().toISOString(),...t},n=new Blob([JSON.stringify(i,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(n),c.download=s,c.click(),URL.revokeObjectURL(c.href)}const L=window.matchMedia("(prefers-reduced-motion: reduce)");class J{constructor(t,e,a,i){this.steps=t,this.intervalMs=e,this.onStep=a,this.onState=i,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(L.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}function Y(s,t){try{const e=localStorage.getItem(s);if(!e)return t;const a=JSON.parse(e);return typeof a=="object"&&a!==null?{...t,...a}:t}catch{return t}}function X(s,t){try{localStorage.setItem(s,JSON.stringify(t))}catch{}}const I="decoder-norm-bench",q=1002,x=document.querySelector("#status"),G=document.querySelector("#error"),m=document.querySelector("#app");let v;const E=s=>s.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),Z=s=>s.replace(/\b(GT-MCC|PW-MCC)\b/g,'<span class="nw">$1</span>');function V(s){const t=r=>{const l=s.claims.find(o=>o.id===r);if(!l)throw new Error(`claim ${r} missing`);return l},e=(r,l)=>E(t(r).display_values[l]),a=r=>r.map(l=>{const o=t(l);return`<p class="claim">${E(o.text)}<span class="evidence">Evidence: ${E(o.label)}, claim ${E(o.id)}</span></p>`}).join(""),i=Y(I,{seed:q});let n=s.cases.find(r=>r.data_seed===i.seed)??s.cases.find(r=>r.data_seed===q)??s.cases[0];m.innerHTML=Z(`
  <section class="first">
    <div class="lead">
      <h1>Does decoder norm growth explain why Standard SAEs match the true features less consistently?</h1>
      <p class="to-bench"><a href="#bench">Open the case bench</a></p>
      <section class="result" aria-labelledby="paper-h">
        <h2 id="paper-h">What the paper reported, synthetic data in Figure ${e("C13",5)}</h2>
        <p>Song, Muhamed and colleagues trained ${e("C2",2)} copies each of a TopK and a Standard sparse autoencoder (SAE) on the same synthetic data and scored how well each recovered the true dictionary (GT-MCC). They report a final GT-MCC of <span class="pair">${e("C13",3)}</span> for TopK against <span class="pair">${e("C13",4)}</span> for Standard, which peaks at <span class="pair">${e("C15",3)}</span> during training and then declines.</p>
      </section>
      <section class="result" aria-labelledby="ours-h">
        <h2 id="ours-h">What we measured, unit-norm decoder columns on ${e("C1",1)} data draws</h2>
        <p class="second">We held the Standard SAE's decoder columns at unit norm and compared it with the released, unconstrained one on ${e("C1",1)} fresh data draws at ${e("C13",0)} samples, ${e("C2",2)} training seeds each.</p>
        <p class="headline"><span class="num">${e("C1",0)}</span><span class="label">mean change in final GT-MCC, unit-norm minus control</span></p>
        <p>${e("C1",2)}% interval <span class="pair">${e("C1",3)}</span> to <span class="pair">${e("C1",4)}</span>; ${e("C2",0)} of ${e("C2",1)} draws went up. Under the rule sealed before the run, that is a tie, and the <span class="pair">${e("C3",1)}</span> target was missed.</p>
        <p>Control result: the released Standard SAE ended at a mean final GT-MCC of <span class="pair">${e("C5",0)}</span>, against <span class="pair">${e("C5",1)}</span> with unit-norm columns. The drop from peak to final GT-MCC was about the same: <span class="pair">${e("C7",0)}</span> in the control and <span class="pair">${e("C7",1)}</span> with unit-norm columns.</p>
      </section>
    </div>
    <section id="bench" class="bench" aria-labelledby="bench-h" tabindex="-1">
      <h2 id="bench-h">Case bench: the extension, one data draw at a time</h2>
      <p class="setting">Standard SAE at ${e("C13",0)} samples, dimensions ${e("C17",1)} and ${e("C17",2)}. Each trace is GT-MCC averaged over ${e("C2",2)} training seeds.</p>
      <fieldset class="draws">
        <legend>Data seed, with its change in final GT-MCC (unit-norm minus control)</legend>
        <div class="draw-grid">
          ${s.cases.map(r=>`<label class="draw" for="draw-${r.data_seed}"><input type="radio" name="draw" id="draw-${r.data_seed}" value="${r.data_seed}"${r===n?" checked":""}><span class="seed">${r.data_seed}</span><span class="chg">${E(r.change)}</span></label>`).join("")}
        </div>
      </fieldset>
      <ul class="key">
        <li><span class="swatch control" aria-hidden="true"></span>Control: the released Standard SAE, decoder norms unconstrained</li>
        <li><span class="swatch unit" aria-hidden="true"></span>Unit-norm: decoder columns projected to norm ${e("C2",0)} after each step</li>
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
        <p>To test the measure where the answer is known, it generates synthetic data from a random true dictionary with ${e("C9",5)} active features per sample. It trains ${e("C2",2)} TopK SAEs, which keep only the largest activations, and ${e("C2",2)} Standard SAEs, which use an L1 sparsity penalty, on the same data. Each run is scored against the true dictionary (GT-MCC) and against the other runs of its type (PW-MCC).</p>
      </div>
      <div>
        <h3>Our reproduction of Figure ${e("C13",5)}, one development draw at ${e("C13",0)} samples</h3>
        ${a(["C13","C14","C15"])}
      </div>
    </div>
  </section>

  <section class="details" aria-labelledby="details-h">
    <h2 id="details-h">Details</h2>
    <details id="extension">
      <summary>Extension results, unit-norm decoder columns on ${e("C1",1)} data draws</summary>
      <div>${a(["C1","C2","C3","C4","C5","C8","C6","C7","C9","C10","C16"])}</div>
    </details>
    <details id="methods">
      <summary>Methods: how the extension was set up and checked</summary>
      <div>
        <p>Each data draw makes a new random true dictionary and ${e("C13",0)} samples. Both arms use the released training code path on the same draw with the same ${e("C2",2)} training seeds, Adam with full batches for ${e("C6",2)} steps and the release's L1 coefficient. The only change in the unit-norm arm is that every decoder column is projected back to norm ${e("C2",0)} after each Adam step.</p>
        <p>The decision rule, the plus or minus ${e("C3",0)} tie margin and the ${e("C3",1)} target were sealed before the run. The primary measure is the paired change in final GT-MCC per draw, unit-norm arm minus control.</p>
        ${a(["C11","C12"])}
      </div>
    </details>
    <details id="limits">
      <summary>Limits of both tests, and work not run</summary>
      <div>
        ${a(["C17","C18"])}
        <p>The unit-norm arm kept the release's L1 coefficient. With columns held at norm ${e("C2",0)}, that is a different effective penalty: final reconstruction loss rose from <span class="pair">${e("C9",6)}</span> to <span class="pair">${e("C9",7)}</span> and L0 fell from <span class="pair">${e("C9",3)}</span> to <span class="pair">${e("C9",4)}</span>, still above the ${e("C9",5)} true active features. A tie at this one coefficient does not rule out a gain at a coefficient tuned for the constrained model.</p>
        <p>The paper's experiments on language-model activations use a Standard SAE whose L1 term is weighted by the decoder column norms. This test covers the synthetic setting only. Prior work was not searched, so nothing here claims novelty.</p>
      </div>
    </details>
    <details id="application">
      <summary>What the case bench does</summary>
      <div>
        <p>Pick one of the ${e("C1",1)} data draws. The chart redraws both arms' GT-MCC traces from the saved run logs, with a bracket from each trace's peak to its final value. Play training replays the traces from the first logged step and stops at the end; it pauses when the tab is hidden and is replaced by the full traces when reduced motion is set.</p>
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
  </section>`);const c=m.querySelector("#chart"),d=m.querySelector("#caption"),$=m.querySelector(".rem-probe"),C=m.querySelector("#play"),S=m.querySelector("#playstate"),w=n.steps.length;let p=w-1;const y=()=>$.getBoundingClientRect().width||16,u=()=>z(c,n,p,y(),"caption"),h=()=>{d.textContent=`Data seed ${n.data_seed}: final GT-MCC changed by ${n.change} with unit-norm columns (vermilion) against the released control (graphite). Each bracket runs from a trace's peak to its final value.`};v=new J(w,20,r=>{p=r,u()},r=>{S.textContent=r==="playing"?"Playing":r==="paused"?"Paused":"Done",C.textContent=r==="playing"?"Pause":"Play training"});const b=()=>{C.hidden=L.matches,L.matches&&(v?.pause(),p=w-1,u())};L.addEventListener("change",b),b(),C.addEventListener("click",()=>{if(v){if(C.textContent==="Pause"){v.pause();return}p>=w-1&&v.jump(0),v.play()}}),m.querySelectorAll("input[name=draw]").forEach(r=>r.addEventListener("change",()=>{const l=s.cases.find(o=>String(o.data_seed)===r.value);l&&(n=l,v?.pause(),p=w-1,S.textContent="Full traces shown",X(I,{seed:n.data_seed}),h(),u())})),m.querySelector("#export").addEventListener("click",()=>{H(`draw-${n.data_seed}-unit-norm-vs-control.json`,{record:"one data draw of the unit-norm decoder extension, Standard SAE",evidence_label:t("C2").label,case:{data_seed:n.data_seed,change:n.change,steps:n.steps,control:n.control,unit_norm:n.unit_norm}},s,["C1","C2","C3","C7"])}),document.querySelectorAll("a[data-open]").forEach(r=>r.addEventListener("click",()=>{const l=document.getElementById(r.dataset.open);l instanceof HTMLDetailsElement&&(l.open=!0)})),m.hidden=!1,h(),u(),new ResizeObserver(()=>u()).observe(c),new ResizeObserver(()=>u()).observe($)}async function D(){x.setAttribute("aria-busy","true"),x.textContent="Loading saved results",G.hidden=!0;try{const s=await R();if(!Array.isArray(s.cases)||s.cases.length===0)throw new Error("no cases");V(s),m.hidden=!1,m.setAttribute("data-ready",""),x.setAttribute("aria-busy","false"),x.textContent=""}catch{x.setAttribute("aria-busy","false"),x.textContent="",G.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{D()});D();
