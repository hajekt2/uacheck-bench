import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from bench import tools  # noqa: E402
from score import count, judge, reading_alarms  # noqa: E402


def answer(failed=None, advice=None):
    return {"failed": failed or {}, "advice": advice or {}}


class Judge(unittest.TestCase):
    def result(self, broken, base, expect="bad"):
        spec = {"files": [{"file": "a", "expect": "base"}, {"file": "b", "expect": expect, "type": "M01", "base": "a"}]}
        return next(judge(spec, {"a": base, "b": broken}))["result"]

    def test_only_what_the_original_does_not_have_counts(self):
        self.assertEqual(self.result(answer({"r": 1}), answer({"r": 1})), "silent")
        self.assertEqual(self.result(answer({"r": 2}), answer({"r": 1})), "fail")
        self.assertEqual(self.result(answer({"r": 1}, {"q": 1}), answer({"r": 1})), "advice")

    def test_no_result_is_not_silence(self):
        self.assertEqual(self.result({"none": "timeout"}, answer()), "none")

    def test_good_files_are_one_group(self):
        spec = {"files": [{"file": "a", "expect": "good", "type": "x"}]}
        self.assertEqual(count(judge(spec, {"a": answer()})), {"good": {"silent": 1, "files": 1}})

    def test_a_rule_name_with_a_space_can_be_a_false_alarm(self):
        spec = {"files": [{"file": "a", "expect": "base"}, {"file": "b", "expect": "bad", "type": "x", "base": "a"}, {"file": "c", "expect": "good"}]}
        answers = {"a": answer(), "b": answer({"ISO 7.1": 1}), "c": answer({"ISO 7.1": 2})}
        self.assertEqual(reading_alarms(spec, answers), {"files": 1, "alarms": 1})


class Readers(unittest.TestCase):
    def test_uacheck_quality_rules_are_advice(self):
        report = {"verdict": "fail", "guidance": {"a": {"category": "conformance"}, "b": {"category": "quality"}},
                  "rules": [{"rule_id": "a", "counts": {"failed": 2}}, {"rule_id": "b", "counts": {"failed": 1}}]}
        read = tools.read_uacheck(json.dumps(report).encode())
        self.assertEqual((dict(read.failed), dict(read.advice)), ({"a": 2}, {"b": 1}))

    def test_text_before_the_json_is_skipped(self):
        read = tools.read_page(b'note\n{"failures": [{"rule_id": "r", "locations": []}]}')
        self.assertEqual(dict(read.failed), {"r": 1})

    def test_no_json_is_no_result(self):
        self.assertRaises(tools.NoResult, tools.read_page, b"")


if __name__ == "__main__":
    unittest.main()
