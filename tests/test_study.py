import unittest
from dataclasses import replace
from statistics import median

from attention import Policy, Sample, distance, replay
from study import compare, load, read, score, wilson


def sample(ms, **changes):
    return replace(Sample(ms, True, "track", 10, 170, 14), **changes)


class DecisionTests(unittest.TestCase):
    def test_three_observations_including_window_edge(self):
        rows = [sample(0), sample(300), sample(600)]
        out = list(replay(rows))
        self.assertEqual([d.target for d in out], [None, None, 10])
        self.assertIsNone(list(replay(rows[:2] + [sample(601)]))[-1].target)

    def test_ambiguity_does_not_choose_a_side(self):
        d, = replay([sample(0, b=11)], Policy(1))
        self.assertEqual(d.reason, "ambiguous")
        self.assertIsNone(d.target)

    def test_disagreement_blocks_new_speech_until_expiry(self):
        rows = [sample(0, a=-10), sample(1499), sample(1500)]
        out = list(replay(rows, Policy(1)))
        self.assertEqual([d.reason for d in out], ["lockout", "lockout", "propose"])

    def test_invalid_face_or_network_resets_speech(self):
        for fault in (sample(100, visual=None), sample(100, audio="fault")):
            rows = [sample(0, audio="idle"), fault, sample(300, speech=False)]
            self.assertEqual(list(replay(rows, Policy(1)))[-1].reason, "no_recent_speech")

    def test_speech_latch_edge(self):
        for ms, target in [(800, 10), (801, None)]:
            rows = [sample(0, audio="idle"), sample(ms, speech=False)]
            self.assertEqual(list(replay(rows, Policy(1)))[-1].target, target)

    def test_recenter_is_not_a_new_proposal(self):
        rows = [sample(0), sample(500, a=-10, visual=-6), sample(2500, audio="idle")]
        out = list(replay(rows, Policy(1)))
        self.assertEqual([d.reason for d in out], ["propose", "cooldown", "recenter"])
        self.assertIsNone(out[-1].target)

    def test_circular_distance_and_yaw_bound(self):
        self.assertEqual(distance(179, -179), 2)
        d, = replay([sample(0, a=36, visual=40)], Policy(1))
        self.assertEqual(d.target, 20)

    def test_bad_inputs(self):
        for s in [sample(-1), sample(1, visual=float("nan")), sample(0)]:
            with self.assertRaises(ValueError):
                list(replay([sample(0), s]))
        with self.assertRaises(ValueError):
            Policy(0)


class OriginalStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials = load()

    def test_trial_by_trial_against_original_record(self):
        self.assertEqual(sum(len(t.rows) for t in self.trials), 1077)
        for t, r in zip(self.trials, read("trials.csv"), strict=True):
            with self.subTest(trial=t.index):
                result = score(t, Policy())
                self.assertEqual(int(r["commands"]), 0)
                self.assertEqual(result.wrong_sign, int(r["wrong_direction_count"]))
                self.assertEqual(result.first is not None, bool(int(r["proposed"])))
                for key, value in [("first_target_deg", result.first),
                                   ("max_error_deg", result.max_error),
                                   ("first_proposal_s", None if result.latency is None
                                    else result.latency / 1000)]:
                    if r[key]:
                        self.assertAlmostEqual(value, float(r[key]), delta=0.000001)
                    else:
                        self.assertIsNone(value)

    def test_all_reference_comparisons(self):
        def by_key(rows):
            return {(row["group"], row["setting"]): row for row in rows}
        actual = by_key(compare(self.trials))
        expected = by_key(read("reference.csv"))
        self.assertEqual(len(actual), 63)
        self.assertEqual(actual.keys(), expected.keys())
        for key, row in actual.items():
            with self.subTest(key=key):
                for metric in ("live", "controls", "wrong_sign", "median_ms", "max_error_deg"):
                    value = expected[key][metric]
                    if value:
                        self.assertAlmostEqual(float(value), row[metric], delta=1e-5)
                    else:
                        self.assertIsNone(row[metric])

    def test_false_proposal_examples(self):
        self.assertEqual([t.index for t in self.trials if t.condition != "live"
                          and score(t, Policy(1)).first is not None], [14, 16])

    def test_median_of_pairs_differs_from_difference_of_medians(self):
        times = [[score(t, Policy(h)).latency for t in self.trials
                  if t.condition == "live"] for h in [2, 3]]
        self.assertAlmostEqual(median(times[1]) - median(times[0]), 630.51365, places=4)
        self.assertAlmostEqual(median(b-a for a, b in zip(*times)), 199.98715, places=4)

    def test_small_control_sample(self):
        self.assertAlmostEqual(wilson(0, 6)[1], 0.390334, places=5)
        self.assertAlmostEqual(wilson(12, 12)[0], 0.757506, places=5)
        with self.assertRaises(ValueError):
            wilson(0, 0)
