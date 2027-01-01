"""Render one standalone explorer for local downloads and the public Pages site."""
from dataclasses import asdict
import json

from attention import replay
from figure import bearing_plot
from study import ROOT, Policy, VARIANTS, load, score, diagnostics, summary


def decision_trace(trial, hits):
    """Show the first alternative proposal through confirmation or the next row."""
    first = score(trial, Policy(hits)).latency
    stop = score(trial, Policy()).latency
    rows = []
    for alt, base in zip(replay(trial.rows, Policy(hits)), replay(trial.rows)):
        if first is None or alt.ms < first:
            continue
        rows.append([round(alt.ms / 1000, 3), alt.reason, base.reason])
        if (stop is None and len(rows) == 2) or (stop is not None and alt.ms >= stop):
            break
    return rows


def render(trials):
    policies = {f"{angle}/{hits}": Policy(hits, angle)
                for angle in range(6, 15, 2) for hits in range(1, 6)}
    policies.update({p.mode: p for p in VARIANTS.values() if p.mode != "fusion"})
    payload = {}
    for key, policy in policies.items():
        rows = [score(t, policy) for t in trials]
        payload[key] = dict(rows=[asdict(o) for o in rows], stats=summary(rows))

    traces = {i: decision_trace(trials[i-1], 2 if i <= 12 else 1)
              for i in (3, 11, 14, 16)}
    data = dict(policies=payload, traces=traces, audit=diagnostics(trials))
    payload_json = json.dumps(data, separators=(",", ":"), allow_nan=False)
    return PAGE.replace("__PAYLOAD__", payload_json).replace("__BEARINGS__", bearing_plot(trials))


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Audio-visual attention on Reachy Mini · Kateryna Pakhomova</title>
<meta name="description" content="Explore the trade-off between early and mistaken turn proposals in 18 recorded trials with Reachy Mini.">
<meta property="og:title" content="Audio-visual attention on Reachy Mini">
<meta property="og:description" content="Compare decision rules and inspect the recordings behind two false turn proposals.">
<meta property="og:image" content="https://katepkh.github.io/reachy-mini-attention-study/attention.png">
<meta property="og:image:width" content="1920"><meta property="og:image:height" content="1008">
<meta property="og:image:alt" content="First proposed angles for 12 live speech trials and outcomes for four playback and two silent trials.">
<style>
:root{--ink:#11243b;--blue:#144fd0;--muted:#465a72;--rule:#c8d3e0;--light:#f2f6fc;--amber:#925103}
*{box-sizing:border-box}body{margin:0;background:white;color:var(--ink);font:17px/1.55 Arial,Helvetica,sans-serif;font-variant-numeric:tabular-nums}
main,header,footer{max-width:1220px;margin:auto;padding:0 42px}
a,summary{color:var(--blue);text-underline-offset:4px}a:hover,summary:hover{text-decoration:underline}
a:focus-visible,select:focus-visible,button:focus-visible,summary:focus-visible{outline:3px solid #ed9a21;outline-offset:4px}
header>div,footer>div,nav,.brand,.links,.legend,.between{display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap}
header>div{border-bottom:1.5px solid var(--ink);padding:22px 0}
.brand{justify-content:start;gap:14px;font-weight:700;font-size:17px;letter-spacing:-.03em}
.brand svg{width:29px;color:var(--blue)}
nav,footer{font-size:15px}nav a,footer a,.links a{text-decoration:none;font-weight:600}
nav{gap:26px}nav a{color:var(--ink)}nav a:last-child{color:var(--blue)}
p{margin:0 0 15px;max-width:76ch}h1,h2,h3{margin:0;text-wrap:balance}
h1{font-size:clamp(42px,4.8vw,64px);line-height:1.03;letter-spacing:-.055em;margin:18px 0 24px}
h2{font-size:clamp(28px,3vw,39px);line-height:1.13;letter-spacing:-.041em;margin:10px 0 18px}
h3{font-size:21px;line-height:1.25;letter-spacing:-.026em;margin:0 0 12px}
.kicker{font-size:12px;letter-spacing:.13em;color:var(--blue);font-weight:700;text-transform:uppercase}
.sub,.note,figcaption,footer{color:var(--muted)}.sub{font-size:clamp(17px,1.55vw,20px);line-height:1.48;max-width:49ch}
.note,figcaption{font-size:14px;line-height:1.5}.note{margin-top:12px}
.hero{display:grid;grid-template-columns:1.15fr 1fr;gap:5%;align-items:center;padding:44px 0 36px}
.links{justify-content:start;font-size:15px;gap:24px;margin-top:26px}
.links .primary{background:var(--blue);padding:12px 18px;border-radius:4px;color:white}
.links .primary:hover{text-decoration:none;background:var(--ink)}
figure{margin:0}figure svg{display:block;width:100%;max-height:375px;overflow:visible}
.legend{justify-content:center;font-size:13px;gap:18px;margin:13px 0 8px}
.legend span:before{content:'';display:inline-block;width:20px;border-top:2px dashed #657892;vertical-align:middle;margin-right:7px}
.legend span+span:before{width:9px;height:9px;border:none;background:var(--blue);border-radius:50%}
figcaption{text-align:center;font-size:13px}
.results{display:grid;grid-template-columns:repeat(4,1fr);border-block:1px solid var(--rule);padding:20px 0;gap:10px}
.results div{padding-left:24px;border-left:1px solid var(--rule)}
.results div:first-child{border:none;padding-left:0}
.results b{display:block;font-size:clamp(32px,3.35vw,44px);letter-spacing:-.05em;line-height:1.25}
.results span{font-size:15px;color:var(--muted)}
.results strong{display:block;font-size:15px;color:var(--blue)}
.scope{font-size:14px;color:var(--muted);margin:15px 0 36px;max-width:none}
section.chapter{padding:42px 0;border-top:1.5px solid var(--ink);scroll-margin-top:10px}
.columns{display:grid;grid-template-columns:1fr 1fr;gap:6%;align-items:start}
.explain{background:var(--light);padding:24px 28px;border-left:3px solid var(--blue)}
.explain p:last-child,section p:last-child{margin-bottom:0}
.explain h3{color:var(--blue)}
.explain hr{border:0;border-top:1px solid var(--rule);margin:20px 0}
details{margin-top:21px}summary{cursor:pointer;font-weight:bold;padding-block:9px}
details[open] summary{margin-bottom:10px}
form{display:grid;grid-template-columns:minmax(220px,1.5fr) 1fr 1fr auto;gap:16px;align-items:end;padding:14px 0 20px}
label,button{font-size:14px;font-weight:bold}
select,button{background:white;border:1px solid #8798ab;border-radius:4px;color:var(--ink);cursor:pointer;min-height:46px;padding:10px 12px}
select{display:block;font:16px Arial;width:100%;margin-top:7px}button:hover{background:var(--light)}
select:disabled{opacity:.75;cursor:default}label[hidden]+button{grid-column:4}
table{width:100%;border-collapse:collapse;text-align:right;font-size:15px;line-height:1.4}
td,th{border-bottom:1px solid #d5deea;padding:9px 10px}
td:first-child,th:first-child{text-align:left;padding-left:0}
td:last-child,th:last-child{padding-right:0}
th{color:var(--muted);font-size:13px;font-weight:600}
#summary td:first-child{width:51%}#summary td:not(:first-child){font-weight:bold}
#summary.same tr>:last-child{display:none}#summary tr>:last-child{color:var(--blue)}
#summary{border-top:1px solid var(--rule)}
#insight{font-size:19px;line-height:1.45;margin-bottom:15px}
.focus{background:#edf3ff}.bad,.bad .judgement{color:var(--amber);font-weight:bold}
.track{height:5px;background:#e2e9f3;position:relative}.bar{width:30%}
.pin{width:2px;height:15px;position:absolute;background:var(--ink);top:-5px;z-index:1}
.fill{height:100%;background:#4074d9}.bad .fill{background:#b07222}
#pair{display:grid;grid-template-columns:1fr 1fr;gap:9px 25px;font-size:13px}
#pair>div{display:grid;grid-template-columns:25px 1fr 55px;align-items:center;gap:6px}
#pair strong{text-align:right}#pair .track{height:8px}
#timing{padding:32px 0 0;margin-top:30px;border-top:1px solid var(--rule)}
#traceTable{table-layout:fixed}#traceTable tr>:first-child{width:23%}
#example{max-width:100%}footer>div{border-top:1px solid var(--ink);padding:22px 0 36px}
@media(max-width:960px){
main,header,footer{padding-inline:26px}.hero{gap:3%;grid-template-columns:1.1fr 1fr}
.links{gap:16px}.legend{gap:10px;font-size:12px}.results div{padding-left:14px}
form{grid-template-columns:1.2fr 1fr 1fr}label[hidden]+button{grid-column:auto}
.columns{gap:4%}select{font-size:15px}.results span,.results strong{font-size:14px}
}
@media(max-width:760px){
main,header,footer{padding-inline:5vw}body{font-size:16px}
header>div{gap:12px;padding:15px 0}nav{font-size:14px}nav a:not(:last-child){display:none}
.brand{font-size:16px;gap:9px}.brand svg{width:24px}
.hero,.columns{grid-template-columns:1fr;gap:25px}.hero{padding:30px 0 22px}
h1{font-size:clamp(34px,8vw,46px);margin:12px 0 16px}.links{font-size:14px;gap:15px;margin-top:20px}
.links .primary{padding:12px 13px}figure svg{max-height:290px}
.results{grid-template-columns:1fr 1fr;row-gap:22px}.results div:nth-child(odd){border:none;padding-left:0}
.results span{display:block}.scope{margin-bottom:25px}.explain{padding:18px}
section.chapter{padding:28px 0}.note{font-size:14px}
form{grid-template-columns:1fr 1fr;gap:14px}form label:first-child,form button{grid-column:1/-1}
form label{min-width:0}label[hidden]+button{grid-column:1/-1}select{font-size:16px}
td,th{font-size:13px;padding:9px 5px}#summary td:first-child{width:49%}
#summary td:not(:first-child){white-space:nowrap}
#trialTable thead{display:none}#trialTable,#trialTable tbody{display:block}
#trialTable tr{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--rule);padding:11px 0;gap:3px}
#trialTable td{padding:0;text-align:left;border:0;font-size:14px}
#trialTable td:nth-child(even){text-align:right}
#trialTable td:first-child:before{content:"Trial "}
#trialTable .judgement{grid-column:1/-1;font-weight:bold}
#trialTable td:nth-child(4){text-align:left}#trialTable td:nth-child(5){text-align:right}
#trialTable td:nth-child(4):before{content:"First target  " }#trialTable td:nth-child(5):before{content:"Time  "}
#trialTable .bar{grid-column:1/-1;width:100%;margin:8px 0 2px}
#pair{gap:10px 14px}#pair>div{gap:3px;grid-template-columns:18px 1fr 47px}
.between label{width:100%}.between{gap:4px}footer>div{gap:12px}
}
</style></head><body>
<header><div>
<div class="brand"><svg viewBox="0 0 46 46" aria-hidden="true"><path d="M3 17v12M13 9v28M23 0v46M33 10v26M43 16v14" stroke="currentColor" stroke-width="6"/></svg>Reachy Mini</div>
<nav aria-label="Study"><a href="#case">Trial 16</a><a href="#compare">Compare rules</a><a href="#evidence">Evidence</a><a href="https://github.com/katepkh/reachy-mini-attention-study">GitHub ↗</a></nav>
</div></header>
<main>
<div class="hero">
<div>
<div class="kicker">Audio-visual perception &nbsp; / &nbsp; Offline study</div>
<h1>When should a robot turn towards a speaker?</h1>
<p class="sub">A robot can hear a voice and see a face without knowing whether they belong together. I tested whether waiting for repeated agreement between sound direction and face position could prevent a turn towards a silent bystander.</p>
<p>The software proposed a turn to the correct side in all 12 live speech trials. It proposed no turns during phone playback or silence.</p>
<div class="links"><a class="primary" href="#compare">Compare rules ↓</a><a href="#case">Examine trial 16 ↓</a></div>
</div>
<figure>
<svg viewBox="0 -15 800 768" role="img" aria-labelledby="plotTitle plotDesc">
<title id="plotTitle">First proposed directions in the 12 live speech trials</title>
<desc id="plotDesc">The robot faces zero degrees. The speaker stood at ten or twenty degrees on either side. Each of the three outer rings shows one repeat per position. Angles are software targets.</desc>
__BEARINGS__
</svg>
<div class="legend"><span>Speaker position</span><span>First proposed direction</span></div>
<figcaption>Three trials at each of four angles. Each blue dot is one trial.</figcaption>
</figure>
</div>
<div class="results" aria-label="Results for the original rule">
<div><strong>Live speech</strong><b>12/12</b><span>Correct direction</span></div>
<div><strong>Phone playback</strong><b>0/4</b><span>False proposals</span></div>
<div><strong>Silence</strong><b>0/2</b><span>False proposals</span></div>
<div><strong>Target accuracy</strong><b>2.65°</b><span>Largest software target error</span></div>
</div>
<p class="scope">I recorded 18 accepted trials with one operator in one setting. The software proposed directions offline. The robot received no movement commands.</p>
<section class="chapter" id="case">
<div class="kicker">Trial 16 &nbsp; / &nbsp; Playback control</div>
<h2>Speech on the left, a silent person on the right</h2>
<div class="columns">
<div>
<p>A phone played a recording 20° to the robot’s left. A person stood silently 20° to its right. A turn towards that person would have been a mistake.</p>
<p>For a moment, the estimated sound direction lined up with the silent person’s face. I counted an update as a <strong>match</strong> when the two directions agreed within 10° and the detector had registered speech in the previous 800 milliseconds.</p>
<p>The question was how many such updates the software should require before proposing a turn.</p>
</div>
<div class="explain">
<h3>Original rule · Three matches</h3>
<p>The software waited for three consistent matches within 600 milliseconds. It never received enough evidence, so it proposed no turn.</p>
<hr>
<h3>Alternative · One match</h3>
<p>Replaying the same recording with a single match as the threshold produced a target <strong>17.36° to the right</strong>, towards the silent person. The camera estimated the face at 21.36° to the right. Applying the study’s −4° offset gave the software target.</p>
</div>
</div>
<details id="guide"><summary>Why did the next update fail to confirm the first?</summary>
<p>At 10.942 s, the last positive speech signal was 789 ms old. The software accepted it for 800 ms. By 11.029 s the signal was 875 ms old. The directions still agreed, but the speech evidence had expired.</p>
<p>The 800 ms limit governs the age of the speech signal. The separate 600 ms window governs how closely together the matches must occur. A match counts a software update. Multiple updates can reuse one face detection.</p>
<a id="readTrace" href="#evidence">Read the decision trace ↓</a>
</details>
</section>
<section class="chapter" id="compare">
<div class="kicker">Interactive comparison &nbsp; / &nbsp; 18 trials</div>
<h2>How much agreement is enough?</h2>
<p>I fixed the three-match rule before testing. Change the number of matches or the maximum angle between sound and face direction to compare the same recordings under different rules.</p>
<form autocomplete="off">
<label>Decision rule<select id="policy"><option value="fusion">Audio and vision</option><option value="vision">Vision only</option><option value="sound">Audio only, front hypothesis</option><option value="ignore_speech">Speech check disabled</option></select></label>
<label>Matches in 600 ms<select id="hits"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option></select></label>
<label>Angular tolerance<select id="angle"><option value="6">6°</option><option value="8">8°</option><option value="10" selected>10°</option><option value="12">12°</option><option value="14">14°</option></select></label>
<button type="button" id="reset">Reset to original</button>
</form>
<div class="columns" aria-live="polite">
<table id="summary" class="same"><thead><tr><th>Outcome</th><th>Original</th><th>Selected</th></tr></thead><tbody id="metrics"></tbody></table>
<div><p id="insight"></p>
<p class="note">A false proposal means the software selected a target during playback or silence. Each trial counts once, even if it contains several proposals.</p>
<p class="note">Time runs from the start of recording to the first proposal in live trials with a target. Maximum error covers all proposed live targets relative to the marked speaker position.</p>
</div></div>
<details id="rows"><summary>Inspect all 18 trial outcomes</summary>
<p class="note">The bar shows the time to the first proposal under the selected rule. The vertical tick shows the original time. Both use a 12-second scale. Negative angles point left, positive angles right.</p>
<table id="trialTable"><thead><tr><th>Trial</th><th>Condition</th><th>Outcome</th><th>First target</th><th>Time</th><th>0 to 12 seconds</th></tr></thead><tbody id="trials"></tbody></table>
</details>
<div class="columns" id="timing">
<div><h3>Would two matches be enough?</h3>
<p>With the original 10° tolerance, two matches gave the same trial-level success counts and an earlier proposal in every live trial. The median saving within each pair was <strong>0.20 s</strong>.</p>
<p class="note">In trials 3 and 11 the first two matches lost support before a third arrived. The original rule had to wait for another opportunity.</p></div>
<div><h3>Time saved with two matches</h3>
<div id="pair"></div><p class="note">Live trials 01–12, compared with the original rule.</p></div>
</div>
</section>
<section class="chapter" id="evidence">
<div class="kicker">Recorded evidence</div>
<div class="between"><h2>How the decision unfolded</h2><label>Example trial<select id="example">
<option value="16">16 · Phone playback</option><option value="14">14 · Silence</option><option value="3">03 · Face unavailable</option><option value="11">11 · Speech signal expired</option></select></label></div>
<p id="why" aria-live="polite"></p>
<table id="traceTable"><thead><tr><th>Elapsed</th><th>Original · Three matches</th><th id="other"></th></tr></thead><tbody id="trace"></tbody></table>
<p class="note">These examples use 10° agreement and the original 800 ms speech limit. They stay fixed when you change the settings above.</p>
</section>
<section class="chapter" id="next">
<div class="kicker">Engineering decision</div>
<h2>Keep three matches as the benchmark</h2>
<div class="columns">
<div><p>The faster rule merits a fresh test. Extending the speech limit from 800 to 900 ms caused the two-match rule to propose turns in both trials 14 and 16. The three-match rule still withheld both.</p>
<p>I would compare the rules with new speakers in different rooms, randomise the trial order and include playback beside the face.</p></div>
<div><p>Only four of seven playback attempts met the protocol. In all four, the phone was on the opposite side. The study tests directional agreement and cannot establish who spoke.</p>
<p>A separate physical prototype failed its motion check. I paused integration until the robot can meet the timing and angle criteria consistently.</p></div>
</div>
<a href="https://github.com/katepkh/reachy-mini-attention-study/blob/main/METHODS.md">Methods, sensitivity analysis and hardware checks ↗</a>
</section>
</main>
<footer><div><span>Kateryna Pakhomova &nbsp; / &nbsp; 2026</span><a href="https://github.com/katepkh/reachy-mini-attention-study">Python code and trial data ↗</a></div></footer>
<script>
const {policies,traces,audit}=__PAYLOAD__, el=id=>document.getElementById(id), base=policies['10/3'];
const sec=x=>x===null?'—':(x/1000).toFixed(2)+' s', deg=x=>x===null?'—':(x>0?'+':'')+x.toFixed(2)+'°';
let savedHits='3', savedAngle='10';
function update(){
 const mode=el('policy').value, fusion=mode==='fusion';
 el('hits').disabled=el('angle').disabled=!fusion;
 if(fusion){
  savedHits=el('hits').value; savedAngle=el('angle').value;
 }else{
  el('hits').value='3'; el('angle').value='10';
 }
 el('angle').parentElement.hidden=mode==='vision'||mode==='sound';
 const key=fusion?el('angle').value+'/'+el('hits').value:mode;
 el('summary').classList.toggle('same',key==='10/3');
 const {rows,stats:s}=policies[key], b=base.stats;
 const metrics=[['Live trials with a proposal',r=>r.live+' / 12'],['Live trials with a wrong direction',r=>r.wrong_trials+' / 12'],
 ['Live trials missed',r=>(12-r.live)+' / 12'],['False proposals in playback',r=>r.phone+' / 4'],
 ['False proposals in silence',r=>r.silent+' / 2'],['Median time to first proposal',r=>sec(r.median_ms)],
 ['Maximum target error',r=>deg(r.max_error_deg).replace('+','')]];
 el('metrics').innerHTML=metrics.map(([k,v])=>'<tr><td>'+k+'</td><td>'+v(b)+'</td><td>'+v(s)+'</td></tr>').join('');
 const notes={'10/3':'The original rule avoided two false proposals that appeared when I replayed the trials with a single match. Select one match to compare the results.',
 '10/2':'Two matches produced earlier proposals in all 12 live trials. Neither rule proposed a turn during playback or silence at these settings.',
 '10/1':'A single match was enough to propose a turn towards a silent person in two trials. Trial 14 was a silence control and a phone played speech in trial 16.',
 'sound':'Using the forward sound estimate alone produced four wrong-direction proposals across three live trials, even though every live trial had a proposal.',
 'vision':'Face position alone gave a target in all six controls. A visible face provided no evidence that the person was speaking.',
 'ignore_speech':'Disabling the speech check moved the first proposal earlier in five live trials, by up to 2.61 s. It left the number of trials with proposals unchanged.'};
 const missed=12-s.live;
 el('insight').textContent=notes[key]||(fusion&&el('hits').value==='5'?
 'Five updates never fit within 600 ms in these live recordings. Even the shortest sequence of five took '+audit.min_span.toFixed(1)+' ms.':
 'The selected rule missed '+missed+' of 12 live speech trials and proposed a turn in '+s.controls+' of six controls.');
 el('trials').innerHTML=rows.map((r,i)=>{
 const label={silent:'Silence',live:'Live speech',phone_opposite:'Phone playback'}[r.condition];
 const proposed=r.first!==null,live=r.condition==='live',bad=live?(!proposed||r.wrong_sign>0):proposed;
 const result=live?(!proposed?'Missed':r.wrong_sign?'Wrong direction':'Correct direction'):(proposed?'False proposal':'No proposal');
 const time=base.rows[i].latency, marker=time===null?'':'<div class="pin" style="left:'+time/120+'%"></div>';
 const bar='<div class="track">'+marker+'<div class="fill" style="width:'+(r.latency||0)/120+'%"></div></div>';
 return '<tr class="'+(bad?'bad':'')+'"><td>'+r.trial+'</td><td>'+label+'</td><td class="judgement">'+result+'</td><td>'+deg(r.first)+'</td><td>'+sec(r.latency)+'</td><td class="bar">'+bar+'</td></tr>';
 }).join('');
}
el('pair').innerHTML=Object.entries(audit.paired).map(([i,d])=>'<div><span>'+i.padStart(2,'0')+'</span><div class="track"><div class="fill" style="width:'+d/30+'%"></div></div><strong>'+sec(d)+'</strong></div>').join('');
function trace(){
 const i=el('example').value;
 el('why').textContent={3:'The camera could no longer supply a usable face position after the second match. The next group of three qualified 2.01 seconds later.',
 11:'The speech signal expired after the second match. The software waited another 2.81 seconds for a qualifying group of three.',
 14:'During silence, the single-match rule proposed a turn 17.30° to the right. By the next update the speech signal was 859 ms old and no longer counted.',
 16:'The single-match rule chose the silent person’s estimated direction, 17.36° to the right. By the next update the speech signal was too old to count.'}[i];
 el('other').textContent=Number(i)<13?'Two matches':'One match';
 const names={pending:'Waiting',no_recent_speech:'Speech signal expired',idle:'No audio track',fault:'Input unavailable',propose:'Turn proposed',aligned:'Already aligned',lockout:'Temporary pause',disagree:'Directions differ',ambiguous:'Ambiguous direction',cooldown:'Waiting after proposal',recenter:'Return to centre'};
 el('trace').innerHTML=traces[i].map(([t,a,b])=>'<tr class="'+([a,b].includes('propose')?'focus':'')+'"><td>'+t.toFixed(3)+' s</td><td>'+(names[b]||b)+'</td><td>'+(names[a]||a)+'</td></tr>').join('');
}
for(const id of ['hits','angle'])el(id).onchange=update;
el('policy').onchange=()=>{
 if(el('policy').value==='fusion'){
  el('hits').value=savedHits; el('angle').value=savedAngle;
 }
 update();
};
el('reset').onclick=()=>{el('policy').value='fusion';el('hits').value='3';el('angle').value='10';update()};
el('example').onchange=trace;
el('readTrace').onclick=()=>{el('example').value='16';trace()};
update();trace();
</script></body></html>
"""


if __name__ == "__main__":
    page = render(load())
    for path in (ROOT / "results/explore.html", ROOT / "docs/index.html"):
        path.parent.mkdir(exist_ok=True)
        path.write_text(page, encoding="utf-8", newline="\n")
