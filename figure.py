"""Generate the README figure from sensor replay. No plotting package needed."""
from html import escape
from statistics import median

from study import ROOT, Policy, load, score, summary, diagnostics

INK, MUTED, BG = "#102d36", "#465e65", "#fafaf7"
TEAL, RED, GRID = "#007567", "#ba411e", "#cbd6d4"


def render(trials):
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1160" '
             'viewBox="0 0 1600 1160" role="img" aria-labelledby="title desc">',
             '<title id="title">When should Reachy Mini turn?</title>',
             '<desc id="desc">Each mark represents one passive trial. Two and three matches '
             'both retain twelve live proposals and reject all six controls.</desc>',
             f'<rect width="1600" height="1160" fill="{BG}"/>']
    add = lines.append

    def text(x, y, s, size=26, colour=INK, weight=400, anchor="start"):
        add(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" '
            f'font-size="{size}" fill="{colour}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{escape(str(s))}</text>')

    def line(x1, y1, x2, y2, col=GRID, width=2):
        add(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{col}" stroke-width="{width}"/>')

    def dot(x, y, kind):
        if kind == "hold":
            add(f'<circle cx="{x}" cy="{y}" r="12" fill="none" stroke="#83969c" stroke-width="2.5"/>')
        elif kind == "wrong":
            for d in [-1, 1]:
                line(x-11, y-11*d, x+11, y+11*d, RED, 6)
        else:
            add(f'<circle cx="{x}" cy="{y}" r="13" fill="{TEAL}"/>')

    text(70, 67, "ROBOT PERCEPTION     /     REACHY MINI", 23, TEAL, 700)
    text(1530, 67, "KATERYNA PAKHOMOVA     /     2026", 23, MUTED, 700, "end")
    line(70, 92, 1530, 92, INK, 3)
    text(68, 189, "When should Reachy Mini turn?", 82, INK, 700)
    text(71, 249, "Offline study of software targets across 18 trials. No motor commands were sent.", 33)
    for x, kind, label in [(86, "yes", "Correct direction"), (482, "wrong", "False turn proposal"),
                           (907, "hold", "No proposal")]:
        dot(x, 317, kind)
        text(x+30, 326, label, 26, MUTED)
    line(70, 359, 1530, 359)
    for x, label in [(75, "Matches"), (367, "Live speech"), (934, "Silent"), (1080, "Phone"), (1340, "Median time")]:
        text(x, 404, label, 29, INK, 700)
    for x, label in [(75, "within 600 ms"), (367, "12 trials at four angles"),
                      (934, "2 trials"), (1080, "4 opposite-side"), (1340, "to first proposal")]:
        text(x, 442, label, 22, MUTED)
    for hits in range(1, 6):
        y = 507 + (hits-1)*84
        outcomes = [score(t, Policy(hits)) for t in trials]
        stats = summary(outcomes)
        if hits == 3:
            add(f'<rect x="56" y="{y-42}" width="1488" height="84" fill="#def0e9"/>')
            text(148, y+9, "PRE-SET", 22, TEAL, 700)
        line(70, y-42, 1530, y-42)
        text(80, y+13, hits, 38, INK, 700)
        if hits == 5:
            text(148, y+9, "INFEASIBLE*", 22, MUTED, 700)
        for j, o in enumerate(outcomes):
            x = 380 + j*43 if j < 12 else (950 + (j-12)*47 if j < 14 else 1096 + (j-14)*48)
            kind = "hold" if o.first is None else ("yes" if o.condition == "live" and
                                                    not o.wrong_sign else "wrong")
            dot(x, y, kind)
        line(1048, y-18, 1048, y+18, "#a9b7b8")
        ms = stats["median_ms"]
        text(1498, y+11, "—" if ms is None else f"{ms/1000:.2f} s", 34, INK, 700, "end")
    line(70, 885, 1530, 885, INK, 3)
    audit = diagnostics(trials)
    text(70, 948, "Three matches removed both false proposals in this replay.", 40, TEAL, 700)
    pair = median(audit["paired"].values()) / 1000
    text(70, 997, f"Two matches also retained all 12 live trials and proposed a median {pair:.2f} s earlier within trials.", 29)
    text(70, 1054, f"* Five updates took at least {audit['min_span']:.1f} ms in live trials. The rule allowed only 600 ms.", 25, MUTED)
    text(70, 1093, "Times start at the first observation and include responding live trials only. Each mark represents one trial.", 23, MUTED)
    text(70, 1126, "One operator, one setup. Only the three-match rule at 10° was set before testing. Updates may reuse detections.", 23, MUTED)
    return "\n".join(lines + ["</svg>", ""])


if __name__ == "__main__":
    (ROOT / "results" / "attention.svg").write_text(render(load()), encoding="utf-8")
