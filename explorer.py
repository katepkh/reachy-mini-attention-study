"""Render one standalone explorer for local downloads and the public Pages site."""
from dataclasses import asdict
import json

from attention import replay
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
    return PAGE.replace("__PAYLOAD__", json.dumps(data, separators=(",", ":"), allow_nan=False))


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>When should Reachy Mini turn? · Kateryna Pakhomova</title>
<meta name="description" content="Compare software decisions across 18 recorded trials of audio-visual attention. Inspect false proposals, timing and control conditions.">
<meta property="og:title" content="Reachy Mini · Interactive perception study">
<meta property="og:description" content="Replay the trade-off between earlier decisions and false turn proposals.">
<meta property="og:image" content="https://raw.githubusercontent.com/katepkh/reachy-mini-attention-study/main/results/attention.png">
<style>
*{box-sizing:border-box}body{margin:auto;padding:28px 5vw 56px;max-width:1190px;background:#fafaf7;color:#102d36;font:17px/1.5 Arial,sans-serif}
a{color:#00695f;text-underline-offset:4px}header,footer,.line{display:flex;flex-wrap:wrap;gap:10px;align-items:baseline;justify-content:space-between}
header{border-bottom:2px solid;padding-bottom:13px;font:bold 13px/1.7 Arial;letter-spacing:.08em}
h1{font-size:clamp(34px,5vw,61px);letter-spacing:-.046em;line-height:1.04;margin:.64em 0 .32em}
p{max-width:850px;margin:8px 0 16px}small,footer,.muted{color:#47616a;font-size:14px}
form{display:flex;gap:16px;flex-wrap:wrap;align-items:end;padding:20px 0}
label{font-weight:bold;font-size:14px}select,button{display:block;border:1px solid #809395;border-radius:4px;font:normal 16px Arial;padding:11px;color:inherit;background:white;cursor:pointer;margin-top:5px;min-height:44px}
button{background:#102d36;color:white;border-color:#102d36}button:hover{background:#00695f}select:disabled{opacity:.5;cursor:default}
strong,.accent{color:#00695f}h2{font-size:24px;letter-spacing:-.025em;margin:30px 0 8px}h3{font-size:18px}
table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}
th,td{text-align:right;white-space:nowrap;padding:8px;border-bottom:1px solid #d7dfdc}
th:first-child,td:first-child{text-align:left;padding-left:0}th{font-size:13px;color:#465e65}
.scroll{overflow-x:auto}.bad{color:#a43119;font-weight:bold}#insight{border-left:4px solid #007567;background:#e4f2ed;padding:14px 18px;margin:18px 0 0;max-width:none;font-size:18px}
#summary{border-top:2px solid}#summary td{font-size:18px}#summary tr:nth-child(2){color:#00695f;font-weight:bold}
#summary td:first-child{font-size:15px}.bar{width:37%;min-width:160px}.track{background:#e1e9e6;height:8px;position:relative}
.pin{height:16px;width:3px;background:#102d36;position:absolute;top:-4px}.fill{background:#007567;height:8px}.bad .fill{background:#bd441d}
footer{border-top:2px solid;padding-top:16px;margin-top:36px}
#pair{display:grid;grid-template-columns:repeat(6,1fr);gap:15px;margin:18px 0 30px;font-size:14px;font-variant-numeric:tabular-nums}
#pair .line{gap:4px;margin-bottom:5px}.line b{font-weight:normal}.focus{background:#e4f2ed}details{margin-top:16px}summary{cursor:pointer;color:#00695f}
@media(max-width:760px){body{padding:18px 4vw 40px;font-size:16px}form{gap:8px}label:first-child,select,button{width:100%}label{flex:auto}#pair{grid-template-columns:repeat(3,1fr)}
#summary tr{display:grid;grid-template-columns:48% 26% 26%}#summary td,#summary th{white-space:normal;font-size:15px;padding:8px 4px}#summary td:first-child{font-size:14px}}
.case{border-top:1px solid #b6c9c5;margin:22px 0 0;padding-top:17px}
.kicker{color:#47616a;font-size:13px;text-transform:uppercase;letter-spacing:.09em;font-weight:bold}
.case p{font-size:19px;max-width:780px;margin:7px 0 14px}
.outcomes{display:grid;grid-template-columns:1fr 1fr;gap:15px;margin:16px 0}
.outcomes div{border-left:3px solid #00695f;padding:12px 18px;background:#e4f2ed}
.outcomes div:first-child{border-color:#a43119;background:#f9eee8}
.outcomes b{display:block;font-size:clamp(20px,2vw,25px);letter-spacing:-.03em}
.outcomes span{font-size:14px}
.case summary{font-weight:bold;line-height:1.3;padding:12px 16px;color:white;background:#00695f;width:fit-content;border-radius:4px}
.case summary:hover{background:#102d36}
.case details p{font-size:16px;margin-top:14px}
.rec{border-block:1px solid #b6c9c5;padding:16px 0;max-width:none;margin:24px 0 0}
#summary.same tr>:last-child{display:none}
:focus-visible{outline:3px solid #cb7119;outline-offset:3px}
@media(max-width:760px){
 .case p{font-size:17px}.outcomes{grid-template-columns:1fr;gap:8px}
 .outcomes div{padding:10px 12px}
 #summary.same tr{grid-template-columns:65% 35%}
 #traceTable{table-layout:fixed}#traceTable td,#traceTable th{font-size:13px;white-space:normal;overflow-wrap:anywhere;padding:7px 3px}
 #traceTable tr>:first-child{width:25%}
 form label{min-width:0}select{max-width:100%}
}
</style></head><body>
<header><span>REACHY MINI &nbsp; / &nbsp; PERCEPTION</span><a href="https://github.com/katepkh/reachy-mini-attention-study">VIEW STUDY ON GITHUB ↗</a></header>
<h1>When should Reachy Mini turn?</h1>
<div class="muted">Offline replay &nbsp; · &nbsp; 18 accepted trials &nbsp; · &nbsp; One operator &nbsp; · &nbsp; No motor commands</div>
<section class="case" aria-label="Trial 16 comparison">
<div class="kicker">Trial 16 &nbsp; / &nbsp; Opposite-side playback</div>
<p>A person stood silently on the right. A phone played speech on the left. Should the robot turn towards the person?</p>
<div class="outcomes">
<div><span>One match required</span><b class="bad">+17.36° proposed</b>False proposal towards the silent person</div>
<div><span>Three matches required (pre-set)</span><b class="accent">No turn proposed</b>The rule waited for more evidence</div>
</div>
<details id="guide"><summary>See why the one-match rule proposed a turn</summary>
<p><b>10.942 s</b> &nbsp; The estimated sound direction briefly lined up with the face. The last speech flag was 789 ms old, just inside its 800 ms limit. The one-match rule accepted the face direction as its target.</p>
<p><b>11.029 s</b> &nbsp; The directions still agreed, but the flag was now 875 ms old. The next update could no longer count towards the three required matches.</p>
<p class="muted">Both rules use 10° agreement and a 600 ms match window here. The one-match comparison was run after collection. A speech flag alone cannot identify who spoke.</p>
</details>
</section>
<p class="rec"><strong>Recommendation</strong> &nbsp; Keep three matches as the benchmark. Two matches proposed sooner in all 12 live trials. Test that advantage on new recordings before changing the rule.</p>
<h2>Compare decision rules</h2>
<p class="muted">The pre-set rule proposed a turn in all 12 live speech trials and withheld it in four playback and two silent trials. Four of seven playback attempts met the protocol. Explore precomputed outcomes below.</p>
<form autocomplete="off">
<label>Decision policy<select id="policy"><option value="fusion">Audio + vision</option><option value="vision">Vision only</option><option value="sound">Audio only, front hypothesis</option><option value="ignore_speech">Speech check disabled</option></select></label>
<label>Matches in 600 ms<select id="hits"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option></select></label>
<label>Angular tolerance<select id="angle"><option value="6">6°</option><option value="8">8°</option><option value="10" selected>10°</option><option value="12">12°</option><option value="14">14°</option></select></label>
<button type="button" id="reset">Restore pre-set rule</button>
</form>
<section aria-live="polite">
<table id="summary" class="same"><thead><tr><th>Trial outcomes</th><th>Pre-set</th><th>Selected</th></tr></thead><tbody id="metrics"></tbody></table>
<p id="insight"></p></section>
<p class="muted">Each trial counts once, even with multiple proposals. Time starts at the first observation, including any wait before speech. Medians cover live trials with proposals. Maximum error compares all live software targets with marked positions.</p>
<h2>Trial by trial</h2>
<p class="muted">Bars show the selected time to first proposal. The dark tick marks the pre-set time. Red rows flag a miss, a wrong direction or a false proposal. Times run from 0 to 12 seconds. On small screens, scroll the table sideways.</p>
<div class="scroll" tabindex="0" role="region" aria-label="Trial outcomes"><table><thead><tr><th>Trial</th><th>Condition</th><th>Decision</th><th>First target</th><th>Time</th><th>0 – 12 seconds</th></tr></thead><tbody id="trials"></tbody></table></div>
<h2>How much earlier did two matches trigger?</h2>
<p>At 10°, two matches proposed earlier on all 12 live trials. The median paired difference was 0.20 s. Two longer gaps came from missed opportunities to confirm a third match.</p>
<div id="pair"></div>
<div class="line"><h2>Inside a decision</h2><label>Fixed comparison<select id="example">
<option value="16">16 · Opposite phone</option><option value="14">14 · Silent face</option><option value="3">03 · Missing visual input</option><option value="11">11 · Speech evidence expired</option></select></label></div>
<p id="why"></p>
<div class="scroll" tabindex="0" role="region" aria-label="Decision trace"><table id="traceTable"><thead><tr><th>Elapsed</th><th id="other"></th><th>Three matches</th></tr></thead><tbody id="trace"></tbody></table></div>
<p class="muted">These examples always use 10° agreement, independent of the controls above. A match is a decision update. Consecutive updates can share a face detection.</p>
<footer><span>Kateryna Pakhomova · 2026</span><a href="https://github.com/katepkh/reachy-mini-attention-study/blob/main/METHODS.md">Protocol and limitations ↗</a></footer>
<script>
const {policies,traces,audit}=__PAYLOAD__, el=id=>document.getElementById(id), base=policies['10/3'];
const sec=x=>x===null?'—':(x/1000).toFixed(2)+' s', deg=x=>x===null?'—':x.toFixed(2)+'°';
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
 const metrics=[['Live trials with a proposal',r=>r.live+' / 12'],['Live trials with wrong direction',r=>r.wrong_trials+' / 12'],
 ['Live trials missed',r=>(12-r.live)+' / 12'],['False proposals · opposite phone',r=>r.phone+' / 4'],
 ['False proposals · silent face',r=>r.silent+' / 2'],['Median time to first proposal',r=>sec(r.median_ms)],
 ['Max. software target error',r=>deg(r.max_error_deg)]];
 el('metrics').innerHTML=metrics.map(([k,v])=>'<tr><td>'+k+'</td><td>'+v(b)+'</td><td>'+v(s)+'</td></tr>').join('');
 const notes={'10/3':'Try one match to see the two false proposals, or two matches to compare timing.',
 '10/2':'Two matches preserved live coverage and control rejection on these trials. A fresh test is needed before changing the rule.',
 '10/1':'One false proposal during silence and one during playback. Inspect trials 14 and 16 below.',
 'sound':'The front acoustic hypothesis gave four wrong-direction proposals across three live trials. Coverage alone hides those errors.',
 'vision':'Vision alone proposed a turn in every control, including both silent trials.',
 'ignore_speech':'Removing the speech check changed first-proposal timing in five live trials by up to 2.61 s. Aggregate trial counts stayed the same.'};
 el('insight').textContent=notes[key]||(fusion&&el('hits').value==='5'?
 'Five recorded updates never fit within 600 ms in the live trials. The shortest span of five recorded updates in a live trial was '+audit.min_span.toFixed(1)+' ms.':
 (12-s.live)+' of 12 live trials missed. '+s.controls+' of 6 controls triggered a proposal. This is an exploratory comparison.');
 el('trials').innerHTML=rows.map((r,i)=>{
 const label={silent:'Silent face',live:'Live speech',phone_opposite:'Phone opposite'}[r.condition];
 const proposed=r.first!==null,live=r.condition==='live',bad=live?(!proposed||r.wrong_sign>0):proposed;
 const result=live?(!proposed?'Missed':r.wrong_sign?'Wrong direction':'Correct direction'):(proposed?'False proposal':'Withheld');
 const time=base.rows[i].latency, marker=time===null?'':'<div class="pin" style="left:'+time/120+'%"></div>';
 const bar='<div class="track">'+marker+'<div class="fill" style="width:'+(r.latency||0)/120+'%"></div></div>';
 return '<tr class="'+(bad?'bad':'')+'"><td>'+r.trial+'</td><td>'+label+'</td><td>'+result+'</td><td>'+deg(r.first)+'</td><td>'+sec(r.latency)+'</td><td class="bar">'+bar+'</td></tr>';
 }).join('');
}
el('pair').innerHTML=Object.entries(audit.paired).map(([i,d])=>'<div><div class="line"><b>'+i.padStart(2,'0')+'</b><strong>'+sec(d)+'</strong></div><div class="track"><div class="fill" style="width:'+d/30+'%"></div></div></div>').join('');
function trace(){
 const i=el('example').value;
 el('why').textContent={3:'Two hits arrived before the visual input became unavailable. The next qualifying group came 2.01 s later.',
 11:'The speech window expired after the second hit. The three-match rule waited another 2.81 s for a complete group.',
 14:'At 8.783 s one match suggested +17.30° during silence. At 9.003 s the speech flag was 859 ms old, beyond its 800 ms limit.',
 16:'One match suggested a +17.36° target towards the silent face. The next update came after the speech window closed.'}[i];
 el('other').textContent=Number(i)<13?'Two matches':'One match';
 const names={pending:'Waiting',no_recent_speech:'Speech expired',idle:'No audio track',fault:'Input unavailable',propose:'Propose',aligned:'Already aligned',lockout:'Blocked'};
 el('trace').innerHTML=traces[i].map(([t,a,b])=>'<tr class="'+([a,b].includes('propose')?'focus':'')+'"><td>'+t.toFixed(3)+' s</td><td>'+(names[a]||a)+'</td><td>'+(names[b]||b)+'</td></tr>').join('');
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
update();trace();
</script></body></html>
"""


if __name__ == "__main__":
    page = render(load())
    for path in (ROOT / "results/explore.html", ROOT / "docs/index.html"):
        path.parent.mkdir(exist_ok=True)
        path.write_text(page, encoding="utf-8", newline="\n")
