"""Build a self-contained viewer from the full geometry/consensus replay grid."""
from dataclasses import asdict
import json
from study import ROOT, Policy, load, score


def render(trials):
    data = {f"{angle}/{hits}": [asdict(score(t, Policy(hits, angle))) for t in trials]
            for angle in range(6, 15, 2) for hits in range(1, 6)}
    compact = json.dumps(data, separators=(",", ":"), allow_nan=False)
    return PAGE.replace("__OUTCOMES__", compact)


PAGE = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>When should Reachy Mini turn? · Kateryna Pakhomova</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:32px 5vw 60px;max-width:1180px;background:#fafaf7;color:#102d36;font:17px/1.45 Arial,sans-serif}
header{display:flex;justify-content:space-between;flex-wrap:wrap;border-bottom:2px solid;padding-bottom:12px;font:bold 13px/1.7 Arial;letter-spacing:.09em}
h1{font-size:clamp(32px,5vw,61px);letter-spacing:-.04em;line-height:1.05;margin:.7em 0 .35em}
p{max-width:840px;margin:10px 0 22px}small,footer{color:#465e65;font-size:14px}
form,.metrics{display:flex;gap:24px;flex-wrap:wrap;margin:26px 0;align-items:end}
label{display:block;font-weight:600;font-size:15px}select,button{display:block;border:1px solid #809395;border-radius:5px;font:inherit;padding:10px 18px;margin-top:6px;color:inherit;background:white;cursor:pointer}
button{font-size:15px;background:#102d36;color:white;border-color:#102d36}
.metrics{border-block:1px solid #9fb1ae;padding:17px 0;justify-content:space-between;gap:13px}
strong{color:#006d5c}b{display:block;font-size:30px;line-height:1.25;font-variant-numeric:tabular-nums}
h2{font-size:23px;letter-spacing:-.02em;margin-bottom:6px}#plot{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px;font-variant-numeric:tabular-nums}
th,td{text-align:left;white-space:nowrap;padding:7px 9px;border-bottom:1px solid #d7dfdc}
th{font-size:13px;color:#465e65}.bad{color:#aa361a;font-weight:bold}.bar{width:38%;min-width:165px}
.track{background:#e3ebe7;height:8px;position:relative}.pin{height:14px;width:3px;background:#64748b;position:absolute;top:-3px}
.fill{background:#007567;height:8px}.bad .fill{background:#bd441d}footer{margin-top:25px}#insight{font-size:19px}
</style>
<header><span>REACHY MINI &nbsp; / &nbsp; SENSOR FUSION</span><span>KATERYNA PAKHOMOVA &nbsp; · &nbsp; 2026</span></header>
<h1>When should Reachy Mini turn?</h1>
<p>Replay 18 passive trials. Change how closely sound and face direction must agree, then choose how many matching observations the system needs within 600 ms.</p>
<form>
<label>Required matches<select id="hits"><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5</option></select></label>
<label>Angular tolerance<select id="angle"><option value="6">6°</option><option value="8">8°</option><option value="10" selected>10°</option><option value="12">12°</option><option value="14">14°</option></select></label>
<button type="button" id="reset">Restore pre-set rule</button>
</form>
<section aria-live="polite"><div class="metrics" id="metrics"></div><p id="insight"></p></section>
<h2>Trial by trial</h2>
<p><small>Bars show time to the first proposed turn, from 0 to 12 seconds. A grey tick marks the pre-set rule on that trial. Scroll across on a narrow screen.</small></p>
<div id="plot"><table><thead><tr><th>Trial</th><th>Condition</th><th>Decision</th><th>First target</th><th>Time</th><th>0 – 12 seconds</th></tr></thead><tbody id="trials"></tbody></table></div>
<footer>Derived from 1,077 numeric observations. Only 3 matches at 10° was set before testing. The other settings reuse those same observations. One operator and one setup limit generalisation. Median times include only live trials with proposals and start at the first observation. No robot commands were sent.</footer>
<script>
const data=__OUTCOMES__, el=id=>document.getElementById(id), base=data['10/3'];
const ms=x=>x===null?'—':(x/1000).toFixed(2)+' s';
function update(){
 const key=el('angle').value+'/'+el('hits').value, rows=data[key];
 const live=rows.filter(r=>r.condition==='live'&&r.first!==null), controls=rows.filter(r=>r.condition!=='live'&&r.first!==null);
 const times=live.map(r=>r.latency).sort((a,b)=>a-b), n=times.length;
 const middle=n?(times[Math.floor((n-1)/2)]+times[Math.floor(n/2)])/2:null;
 const stats=[['Live trials with proposals',n+' / 12'],['False proposals',controls.length+' / 6'],['Median time',ms(middle)],['Max. live target error',n?Math.max(...live.map(r=>r.max_error)).toFixed(2)+'°':'—']];
 el('metrics').innerHTML=stats.map(([k,v])=>'<div><small>'+k+'</small><b>'+v+'</b></div>').join('');
 const notes={'10/3':'The pre-set rule withheld every control. Try two matches to compare response times.',
 '10/2':'All 12 live trials still triggered. The median paired saving was 0.20 s. Test this setting again on fresh trials.',
 '10/1':'A silent face and a person opposite phone playback triggered false proposals. See trials 14 and 16.'};
 el('insight').textContent=notes[key]||('Exploratory replay. '+(12-n)+' live trials missed. '+controls.length+' controls triggered a proposal.');
 el('trials').innerHTML=rows.map((r,i)=>{
 const label={silent:'Silent face',live:'Live speech',phone_opposite:'Phone opposite'}[r.condition];
 const proposed=r.first!==null, bad=r.condition==='live'?(!proposed||r.wrong_sign>0):proposed;
 const marker=base[i].latency===null?'':'<div class="pin" style="left:'+base[i].latency/120+'%"></div>';
 const bar='<div class="track">'+marker+'<div class="fill" style="width:'+(r.latency||0)/120+'%"></div></div>';
 return '<tr class="'+(bad?'bad':'')+'"><td>'+r.trial+'</td><td>'+label+'</td><td>'+(proposed?'Propose':'Hold')+'</td><td>'+(proposed?r.first.toFixed(1)+'°':'—')+'</td><td>'+ms(r.latency)+'</td><td class="bar">'+bar+'</td></tr>';
 }).join('');
}
for(const name of ['hits','angle'])el(name).onchange=update;
el('reset').onclick=()=>{el('hits').value='3';el('angle').value='10';update()};
update();
</script></html>
"""

if __name__ == "__main__":
    (ROOT / "results" / "explore.html").write_text(render(load()), encoding="utf-8")
