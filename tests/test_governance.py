import unittest

from tools.governance import validate_manifest, validate_task


class GovernanceTests(unittest.TestCase):
    def test_research_period_rejects_2026_and_bad_dates(self):
        for end in ('2026-01-01', 'not-a-date'):
            with self.subTest(end=end), self.assertRaises(ValueError):
                validate_manifest({'datasets': [{'start': '2017-01-01', 'end': end}]})

    def test_accepts_pre_2017_warmup_through_2025(self):
        validate_manifest({'datasets': [{'start': '2016-01-01', 'end': '2025-12-31'}]})

    def test_rejects_mismatched_or_incomplete_admission(self):
        with self.assertRaises(ValueError):
            validate_task({'task_id': 'a', 'status': 'RUNNING', 'native_codex_started': True},
                          {'task_id': 'b'})
        with self.assertRaises(ValueError):
            validate_task({'task_id': 'a', 'status': 'RUNNING', 'native_codex_started': True},
                          {'task_id': 'a'})

    def test_not_admitted_never_claims_native_execution(self):
        with self.assertRaises(ValueError):
            validate_task({'task_id': 'a', 'status': 'PUBLISHED_NOT_ADMITTED',
                           'native_codex_started': True}, {'task_id': 'a'})


if __name__ == '__main__':
    unittest.main()
