import hashlib
import json
import unittest
from dataclasses import replace
from math import atan2, degrees
from unittest.mock import patch
from xml.etree import ElementTree

import explorer
import figure
from study import (ROOT, VARIANTS, Policy, diagnostics, load, read, score, shortest_span,
                   speech_sensitivity, summary, validate_sample, wilson)


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials = load()
        cls.audit = diagnostics(cls.trials)

    def test_public_manifest(self):
        directory = ROOT / "data"
        files = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(set(files), {p.name for p in directory.iterdir()} - {"manifest.json"})
        for name, expected in files.items():
            content = (directory / name).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(content).hexdigest(), expected, name)

    def test_ledger(self):
        ledger = read("attempt_ledger.csv")
        self.assertEqual(len(ledger), 21)
        self.assertEqual(sum(r["condition"] == "phone_opposite" for r in ledger), 7)
        self.assertEqual([int(r["trial"]) for r in ledger if r["disposition"] == "accepted"],
                         list(range(1, 19)))
        self.assertEqual([int(r["trial"]) for r in ledger if r["disposition"] == "noncompliant"],
                         [17, 18, 18])
        for r in ledger:
            self.assertEqual(r["condition"], self.trials[int(r["trial"])-1].condition)
            self.assertEqual(r["position_ok"] == r["speech_or_playback_ok"] == "1",
                             r["disposition"] == "accepted")

    def test_corrupt_schedule(self):
        labels = read("trials.csv")
        labels[0]["condition"] = "unknown"
        with patch("study.read", side_effect=lambda f: labels if f == "trials.csv" else read(f)):
            with self.assertRaises(ValueError):
                load()

    def test_incomplete_tracking(self):
        with self.assertRaises(ValueError):
            validate_sample(replace(self.trials[0].rows[0], audio="track", b=None))

    def test_split_controls(self):
        for key, expected in zip(VARIANTS, [(0, 0), (1, 1), (0, 0), (4, 2), (3, 1)], strict=True):
            stats = summary(score(t, VARIANTS[key]) for t in self.trials)
            self.assertEqual((stats["phone"], stats["silent"]), expected)
        self.assertAlmostEqual(wilson(0, 4)[1], 0.48989, places=5)

    def test_audio_direction(self):
        stats = summary(score(t, Policy(mode="sound")) for t in self.trials)
        self.assertEqual((stats["live"], stats["wrong_sign"], stats["wrong_trials"]), (12, 4, 3))

    def test_live_window(self):
        self.assertTrue(all(shortest_span(t) > 600 for t in self.trials[:12]))
        self.assertAlmostEqual(self.audit["min_span"], 629.8848, places=4)
        self.assertEqual(self.audit["distinct"], 46)

    def test_visual_reuse(self):
        self.assertEqual(self.audit["reuse"], [4, 7, 8, 9, 12])
        self.assertTrue(all(len(g) == 3 for g in self.audit["support"].values()))
        self.assertEqual(len(set(self.audit["support"][12])), 1)

    def test_paired_times(self):
        savings = self.audit["paired"]
        self.assertTrue(all(x > 0 for x in savings.values()))
        self.assertEqual([i for i,x in savings.items() if x > 2000], [3, 11])
        self.assertEqual([round(savings[i]/1000, 2) for i in [3, 11]], [2.01, 2.81])

    def test_speech_timing(self):
        delta = self.audit["speech"]
        self.assertEqual([i for i,x in delta.items() if x], [3, 4, 7, 11, 12])
        self.assertEqual(round(max(delta.values())/1000, 2), 2.61)

    def test_speech_interaction(self):
        rows = list(speech_sensitivity(self.trials))
        self.assertEqual(len(rows), 21)
        for lifetime, expected in [(600, [0, 0, 0]), (800, [2, 0, 0]), (900, [2, 2, 0])]:
            block = [r for r in rows if r["speech_latch_ms"] == lifetime]
            self.assertEqual([r["hits"] for r in block], [1, 2, 3])
            self.assertEqual([r["controls"] for r in block], expected)
            for row in block:
                self.assertEqual((row["live"], row["wrong_sign"]), (12, 0))
                self.assertEqual(row["phone"], row["silent"])

    def test_control_traces_include_next_update(self):
        # Trial 14 has a gap of 220 ms. A 200 ms excerpt hid the expiry.
        for number, first, following in [(14, 8.783, 9.003), (16, 10.942, 11.029)]:
            trial = self.trials[number - 1]
            self.assertEqual(explorer.decision_trace(trial, 1), [
                [first, "propose", "pending"],
                [following, "no_recent_speech", "no_recent_speech"]])

    def test_trace_handles_end_of_recording(self):
        trial = self.trials[13]
        last = replace(trial, rows=tuple(s for s in trial.rows if s.ms < 9000))
        self.assertEqual(explorer.decision_trace(last, 1), [[8.783, "propose", "pending"]])
        self.assertEqual(explorer.decision_trace(trial, 3), [])

    def test_live_traces_keep_confirmation(self):
        for index in (3, 11):
            trace = explorer.decision_trace(self.trials[index - 1], 2)
            self.assertEqual(trace[0][1:], ["propose", "pending"])
            self.assertEqual(trace[-1][2], "propose")

    def test_guided_example_timing(self):
        for index, ages in [(14, [639, 859]), (16, [789, 875])]:
            trial = self.trials[index - 1]
            proposal = score(trial, Policy(1))
            start = next(i for i, r in enumerate(trial.rows) if r.ms == proposal.latency)
            last = max(s.ms for s in trial.rows[:start+1] if s.speech)
            self.assertEqual([round(s.ms-last) for s in trial.rows[start:start+2]], ages)
            if index == 16:
                self.assertEqual(round(proposal.first, 2), 17.36)

    def test_plotted_angles_match_first_live_targets(self):
        svg = ElementTree.fromstring(figure.render(self.trials))
        dots = [node for node in svg.iter() if "data-trial" in node.attrib]
        expected = {t.index: score(t, Policy()).first for t in self.trials
                    if t.condition == "live"}
        self.assertCountEqual([int(dot.get("data-trial")) for dot in dots], list(expected))
        for dot in dots:
            angle = degrees(atan2(float(dot.get("cx")) - 400, 706 - float(dot.get("cy"))))
            self.assertAlmostEqual(angle, expected[int(dot.get("data-trial"))], delta=0.002)

    def test_shared_graphics(self):
        page = explorer.render(self.trials)
        self.assertNotIn("__BEARINGS__", page)
        self.assertIn(figure.bearing_plot(self.trials), page)
        self.assertEqual((ROOT / "results/attention.png").read_bytes(),
                         (ROOT / "docs/attention.png").read_bytes())

    def test_generated_assets(self):
        svg = figure.render(self.trials)
        ElementTree.fromstring(svg)
        self.assertEqual(svg, (ROOT / "results/attention.svg").read_text(encoding="utf-8"))
        page = explorer.render(self.trials)
        for path in ["results/explore.html", "docs/index.html"]:
            self.assertEqual(page, (ROOT / path).read_text(encoding="utf-8"))
        self.assertNotIn("__PAYLOAD__", page)
