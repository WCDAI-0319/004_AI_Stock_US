import unittest
import json

from tools.routing_guard import LEVELS, inspect_mappings, route


class RoutingReuseTests(unittest.TestCase):
    def test_l3_default_promotes_62_without_promoting_l4_l5_l6(self):
        data = inspect_mappings(json.loads(LEVELS.read_bytes()))
        self.assertEqual(set(data['proposed']), set(data['active']))
        self.assertEqual(data['active']['L3']['profile'], 'SOL_62_HIGH')
        self.assertEqual(data['active']['L3'], data['proposed']['L3'])
        self.assertEqual([(data['active'][f'L{i}']['model'], data['active'][f'L{i}']['reasoning']) for i in (4, 5)],
                         [('gpt-6.1-sol', effort) for effort in ('xhigh', 'max')])
        self.assertEqual(data['proposed']['L1'], data['active']['L1'])
        self.assertEqual(data['proposed']['L2'], data['active']['L2'])
        self.assertEqual([(data['proposed'][f'L{i}']['model'], data['proposed'][f'L{i}']['reasoning']) for i in (3, 4, 5)],
                         [('gpt-6.2-sol', effort) for effort in ('high', 'xhigh', 'max')])
        self.assertEqual(data['proposed']['L6']['model'], 'gpt-6.2-astra')
        self.assertTrue(data['proposed']['L6']['sealed'])
        self.assertFalse(data['proposed']['L6']['automatic_eligible'])
        self.assertFalse(data['automatic_routing_enabled'])
    def test_existing_compatible_agent_must_be_reused(self):
        agents = [{"agent_id": "old", "project": "004_AI_Stock_US", "status": "completed",
                   "previous_result_saved": True, "context_compatible": True, "scope_compatible": True,
                   "requested_configuration": {"profile": "SOL_62_HIGH", "model": "gpt-6.2-sol", "reasoning": "high"}}]
        self.assertEqual(route("L3", agents, True, "want new")["decision"], "FOLLOWUP")

    def test_missing_inventory_or_agent_state_blocks(self):
        self.assertEqual(route("L3", [], False, "new")["reason"], "AGENT_INVENTORY_UNVERIFIED")
        self.assertEqual(route("L3", [{"agent_id": "x", "status": "unknown"}], True, "new")["decision"], "BLOCKED_NATIVE")

    def test_new_requires_reason(self):
        self.assertEqual(route("L3", [], True)["reason"], "SPAWN_REASON_REQUIRED")
        self.assertEqual(route("L3", [], True, "no existing agent")["decision"], "SPAWN_ELIGIBLE_NOT_EXECUTED")

    def test_l6_never_silent(self):
        self.assertEqual(route("L6", [], True, "need stronger model")["reason"], "L6_USER_APPROVAL_REQUIRED")

    def test_same_level_but_incompatible_config_does_not_reuse(self):
        agents = [{"agent_id": "old", "project": "004_AI_Stock_US", "status": "idle",
                   "previous_result_saved": True, "context_compatible": True, "scope_compatible": True,
                   "requested_configuration": {"profile": "SOL_62_HIGH", "model": "gpt-6.2-sol", "reasoning": "medium"}}]
        self.assertEqual(route("L3", agents, True, "config mismatch")["decision"], "SPAWN_ELIGIBLE_NOT_EXECUTED")

    def test_legacy_l3_agent_is_not_reused_for_new_work(self):
        agents = [{"agent_id": "legacy", "project": "004_AI_Stock_US", "status": "idle",
                   "previous_result_saved": True, "context_compatible": True, "scope_compatible": True,
                   "requested_configuration": {"profile": "SOL_HIGH", "model": "gpt-6.1-sol", "reasoning": "high"}}]
        self.assertEqual(route("L3", agents, True)["reason"], "SPAWN_REASON_REQUIRED")

    def test_cross_project_agent_cannot_get_writer_reuse(self):
        agents = [{"agent_id": "other", "project": "003_AI_Stock", "status": "idle",
                   "previous_result_saved": True, "context_compatible": True, "scope_compatible": True,
                   "requested_configuration": {"profile": "SOL_62_HIGH", "model": "gpt-6.2-sol", "reasoning": "high"}}]
        self.assertEqual(route("L3", agents, True, "cross-project forbidden")["decision"], "SPAWN_ELIGIBLE_NOT_EXECUTED")


if __name__ == "__main__":
    unittest.main()
