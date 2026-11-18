import unittest

from tools.native_research_routing import observed_run, resolve_pinned


class NativeResearchRoutingTests(unittest.TestCase):
    def setUp(self):
        self.mapping = {
            "work_classes": {"L3": {"profile": "SOL_HIGH"}, "L6": {"profile": "ASTRA"}},
            "proposed_work_classes": {"L3": "SOL_62_HIGH"},
            "profiles": {
                "SOL_HIGH": {"model": "gpt-6.1-sol", "reasoning": "high"},
                "SOL_62_HIGH": {"model": "gpt-6.2-sol", "reasoning": "high"},
                "ASTRA": {"model": "gpt-6-astra", "reasoning": "xhigh", "sealed": True},
            },
        }
        self.binding = {"work_class": "L3", "requested_main_profile": "SOL_62_HIGH",
                        "requested_main_model": "gpt-6.2-sol", "requested_main_effort": "high"}
        self.entries = [
            {"type": "session_meta", "payload": {"id": "thread", "originator": "Codex Desktop"}},
            {"type": "event_msg", "payload": {"turn_id": "turn", "type": "task_started"}},
            {"type": "turn_context", "payload": {"turn_id": "turn", "model": "gpt-6.2-sol", "effort": "high"}},
        ]

    def test_bound_native_turn_requires_host_effort_and_matching_thread(self):
        config = resolve_pinned(self.mapping, self.binding)
        self.assertEqual(observed_run(self.entries, "thread", "turn", config)["effort"], "high")
        self.entries[-1]["payload"].pop("effort")
        with self.assertRaisesRegex(ValueError, "reported effort"):
            observed_run(self.entries, "thread", "turn", config)
        with self.assertRaisesRegex(ValueError, "thread"):
            observed_run(self.entries, "another-thread", "turn", config)

    def test_active_legacy_snapshot_and_new_pinned_proposal_both_resolve(self):
        self.assertEqual(resolve_pinned(self.mapping, self.binding)["model"], "gpt-6.2-sol")
        legacy = dict(self.binding, requested_main_model="gpt-6.1-sol", requested_main_profile="SOL_HIGH")
        self.assertEqual(resolve_pinned(self.mapping, legacy)["model"], "gpt-6.1-sol")
        with self.assertRaisesRegex(ValueError, "exact"):
            resolve_pinned(self.mapping, dict(self.binding, requested_main_effort="medium"))

    def test_conflicting_host_metadata_fails_closed(self):
        config = resolve_pinned(self.mapping, self.binding)
        conflicting = {**self.entries[-1], "payload": {**self.entries[-1]["payload"], "model": "gpt-6.1-sol"}}
        with self.assertRaisesRegex(ValueError, "model"):
            observed_run([*self.entries, conflicting], "thread", "turn", config)

    def test_sealed_profile_requires_separate_authority(self):
        binding = dict(self.binding, work_class="L6", requested_main_profile="ASTRA",
                       requested_main_model="gpt-6-astra", requested_main_effort="xhigh")
        with self.assertRaisesRegex(ValueError, "sealed"):
            resolve_pinned(self.mapping, binding)
