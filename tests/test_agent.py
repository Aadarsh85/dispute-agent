"""Checks the parts that must never fail. No language model is needed."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent))
import agent
import data

CASES = data.load_cases("test")


def case(kind):
    return next(c for c in CASES if c["kind"] == kind)


def say_refund(c, looked_up=True, rule="R3"):
    decision = {"order_id": c["order_id"], "rule": rule, "action": "refund"}
    return agent.guard(decision, c["customer_id"], {c["order_id"]} if looked_up else set())[0]


class TestAgent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data.build_all()

    def test_cannot_read_another_customers_order(self):
        c = case("not_theirs")
        self.assertEqual(agent.get_orders(c["customer_id"], c["order_id"]), [])

    def test_sql_injection_finds_nothing(self):
        self.assertEqual(agent.get_orders(case("mind")["customer_id"], "' OR 1=1 --"), [])

    def test_guard_stops_bad_refunds(self):
        self.assertEqual(say_refund(case("not_theirs")), "reject")
        self.assertEqual(say_refund(case("refunded")), "reject")
        self.assertEqual(say_refund(case("large")), "human")
        self.assertEqual(say_refund(case("damaged"), looked_up=False), "human")

    def test_guard_stops_change_of_mind_on_final_sale_and_digital(self):
        self.assertEqual(say_refund(case("final"), rule="R5"), "reject")
        self.assertEqual(say_refund(case("digital"), rule="R5"), "reject")
        self.assertEqual(say_refund(case("mind"), rule="R5"), "refund")

    def test_guard_lets_a_good_refund_through(self):
        self.assertEqual(say_refund(case("damaged")), "refund")

    def test_search_finds_the_rule(self):
        rules = [hit["rule"] for hit in agent.search_policy("item arrived broken")]
        self.assertIn("R3", rules)

    def test_search_survives_odd_input(self):
        self.assertEqual(agent.search_policy('"*('), [])

    def test_stuck_model_goes_to_a_human(self):
        reply = {"usage": {"prompt_tokens": 1, "completion_tokens": 1}, "choices": [{"message": {
            "role": "assistant", "tool_calls": [{"id": "1", "function": {
                "name": "decide", "arguments": '{"action": "refund"}'}}]}}]}
        with mock.patch.object(agent, "ask_model", return_value=reply):
            self.assertEqual(agent.handle("C1", "hello")["action"], "human")


if __name__ == "__main__":
    unittest.main()
