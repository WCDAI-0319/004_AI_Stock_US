import unittest

from tools.routing_guard import route


class RoutingReuseTests(unittest.TestCase):
    def test_existing_compatible_agent_must_be_reused(self):
        agents = [{"agent_id": "old", "project": "004_AI_Stock_US", "status": "completed",
                   "previous_result_saved": True, "context_compatible": True, "scope_compatible": True,
                   "requested_configuration": {"profile": "SOL_HIGH", "model": "gpt-6.1-sol", "reasoning": "high"}}]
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
                   "requested_configuration": {"profile": "SOL_HIGH", "model": "gpt-6.1-sol", "reasoning": "medium"}}]
        self.assertEqual(route("L3", agents, True, "config mismatch")["decision"], "SPAWN_ELIGIBLE_NOT_EXECUTED")

    def test_cross_project_agent_cannot_get_writer_reuse(self):
        agents = [{"agent_id": "other", "project": "003_AI_Stock", "status": "idle",
                   "previous_result_saved": True, "context_compatible": True, "scope_compatible": True,
                   "requested_configuration": {"profile": "SOL_HIGH", "model": "gpt-6.1-sol", "reasoning": "high"}}]
        self.assertEqual(route("L3", agents, True, "cross-project forbidden")["decision"], "SPAWN_ELIGIBLE_NOT_EXECUTED")


if __name__ == "__main__":
    unittest.main()
