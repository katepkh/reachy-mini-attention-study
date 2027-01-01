"""Generate the directional plot and publication figure from the recorded trials."""
from html import escape
from math import radians, sin, cos

from study import ROOT, Policy, score, summary

INK, MUTED, BLUE = "#11243b", "#465a72", "#144fd0"
RULE, GRID = "#b8c7d8", "#d5e0ec"
FONT = "Arial, Helvetica, sans-serif"


def label(x, y, value, size, colour=INK, weight=400, align="start", spacing=0):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
            f'font-weight="{weight}" fill="{colour}" text-anchor="{align}" '
            f'letter-spacing="{spacing}">{escape(str(value))}</text>')


def bearing_plot(trials):
    """Angles encode software targets. Radius separates repeats at the same mark."""
    def point(angle, radius):
        a = radians(angle)
        return f"{400 + sin(a)*radius:.2f},{706 - cos(a)*radius:.2f}"

    parts = []
    add = parts.append

    def stroke(d, colour, width=1.5, attrs=""):
        add(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" {attrs}/>')

    def arc(r, colour, width=1.5):
        stroke(f'M{point(-32,r)} A{r},{r} 0 0 1 {point(32,r)}', colour, width)

    def ray(a, start, stop, colour, width=1.5, attrs=""):
        stroke(f'M{point(a,start)} L{point(a,stop)}', colour, width, attrs)

    radii = (515, 567, 619)
    for r in (125, 250, 375, *radii):
        arc(r, GRID)
    for a in range(-30, 31, 5):
        if a in (-20, -10, 10, 20):
            ray(a, 36, 658, "#657892", 2.5, 'stroke-dasharray="7 7"')
        else:
            ray(a, 36, 658, RULE if a == 0 else GRID)
    for a in range(-32, 33):
        major = a % 10 == 0
        ray(a, 658, 678 if major else 672 if a % 5 == 0 else 665,
            INK if major else "#8194aa", 2.5 if major else 1.5)
        if major:
            x, y = point(a, 704).split(",")
            value = f"{a:+d}°".replace("-", "−") if a else "0°"
            add(label(x, round(float(y)+10, 2), value, 25,
                      INK if abs(a) in (10, 20) else MUTED, 600, "middle"))
    arc(658, INK, 2)
    marks = {}
    dots = []
    for trial in trials:
        if trial.condition != "live":
            continue
        result = score(trial, Policy())
        if result.first is None:
            raise ValueError("Missing live proposal in reference data")
        target = result.first
        repeat = marks.get(trial.mark, 0)
        radius = radii[repeat]
        marks[trial.mark] = repeat + 1
        ray(target, 38, radius, BLUE, 2, 'opacity="0.42"')
        x, y = point(target, radius).split(",")
        dots.append(f'<circle data-trial="{trial.index}" cx="{x}" cy="{y}" r="10" '
                    f'fill="{BLUE}" stroke="white" stroke-width="3"><title>'
                    f'Trial {trial.index} · speaker {trial.mark:+.0f}° · first target '
                    f'{target:+.2f}°</title></circle>')
    parts.extend(dots)
    add(f'<circle cx="400" cy="706" r="36" stroke="{RULE}" stroke-width="2" fill="white"/>')
    add(f'<circle cx="400" cy="706" r="29" fill="{INK}"/>')
    add('<path d="M400 687 L413 719 L400 713 L387 719 Z" fill="white"/>')
    for x in (316, 475):
        stroke(f"M{x} 706h9", MUTED, 2)
        stroke(f"M{x+4.5} 701.5v9", MUTED, 2)
    return "\n".join(parts)


def render(trials):
    """A 1.91:1 landscape plate for the README and professional link previews."""
    base = summary(score(t, Policy()) for t in trials)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1008" '
             'viewBox="0 0 1920 1008" role="img" aria-labelledby="title desc">',
             '<title id="title">Audio-visual attention on Reachy Mini</title>',
             '<desc id="desc">Twelve proposed directions across four speaker positions. '
             'Each ring separates a repeat. No false proposals in four playback trials '
             'and two silent trials. No commands were sent to the robot.</desc>',
             '<rect width="1920" height="1008" fill="white"/>']
    add = parts.append

    def rule(y, colour=RULE, width=2):
        add(f'<path d="M82 {y}H1838" stroke="{colour}" stroke-width="{width}"/>')

    for i, h in enumerate([12, 28, 46, 26, 14]):
        add(f'<rect x="{82+i*10}" y="{73-h/2}" width="6" height="{h}" fill="{BLUE}"/>')
    add(label(150, 82, "ROBOTIC PERCEPTION", 25, BLUE, 700, spacing=3))
    add(label(1838, 82, "Kateryna Pakhomova    /    2026", 28, MUTED, 400, "end"))
    rule(120, INK, 2.5)
    add(label(78, 248, "Audio-visual attention", 88, INK, 700, spacing=-3.2))
    add(label(78, 347, "on Reachy Mini", 88, INK, 700, spacing=-3.2))
    for i, s in enumerate([
            "The software proposed a turn only when the",
            "estimated sound direction aligned with a face",
            "three times within 600 milliseconds."]):
        add(label(83, 432+i*49, s, 36, MUTED))
    add(f'<path d="M82 595H976" stroke="{RULE}" stroke-width="2"/>')
    for x, value, title, note in [
            (82, f"{base['live']-base['wrong_trials']}/12", "Live speech", "Correct direction"),
            (434, f"{base['phone']}/4", "Phone playback", "False proposals"),
            (755, f"{base['silent']}/2", "Silence", "False proposals")]:
        add(label(x, 661, title, 29, INK, 600))
        add(label(x-3, 758, value, 84, BLUE, 700, spacing=-3))
        add(label(x, 810, note, 27, MUTED))
    add('<g transform="translate(1095 168) scale(.87)">')
    add(bearing_plot(trials))
    add('</g>')
    add(f'<path d="M1114 855h48" stroke="#657892" stroke-width="3" stroke-dasharray="8 6"/>')
    add(label(1175, 864, "Speaker position", 25, MUTED))
    add(f'<circle cx="1451" cy="855" r="9" fill="{BLUE}"/>')
    add(label(1473, 864, "First proposed direction", 25, MUTED))
    rule(905)
    add(label(82, 965, "Offline replay   /   18 trials   /   One operator   /   No motor commands", 27, MUTED))
    add(label(1838, 965, f"Maximum software target error   {base['max_error_deg']:.2f}°",
              27, INK, 600, "end"))
    return "\n".join(parts + ["</svg>", ""])


if __name__ == "__main__":
    from study import load
    (ROOT / "results/attention.svg").write_text(render(load()), encoding="utf-8", newline="\n")
