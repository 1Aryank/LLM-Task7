import unittest

from backward_chainer import BackwardChainer, Term, parse_rule, unify_predicates


class BackwardChainerTests(unittest.TestCase):
    def setUp(self):
        self.engine = BackwardChainer.from_strings(
            [
                "parent(alice, bob).",
                "parent(bob, carol).",
                "parent(alice, diana).",
                "parent(diana, emma).",
                "grandparent(?x, ?z) :- parent(?x, ?y), parent(?y, ?z).",
                "ancestor(?x, ?y) :- parent(?x, ?y).",
                "ancestor(?x, ?z) :- parent(?x, ?y), ancestor(?y, ?z).",
                "loop(?x) :- loop(?x).",
            ]
        )

    def test_fact_succeeds(self):
        self.assertTrue(self.engine.entails("parent(alice, bob)"))

    def test_unknown_fact_fails(self):
        self.assertFalse(self.engine.entails("parent(carol, alice)"))

    def test_two_step_rule(self):
        self.assertTrue(self.engine.entails("grandparent(alice, carol)"))

    def test_variable_query_returns_all_answers(self):
        answers = {answer["?who"].name for answer in self.engine.query("grandparent(alice, ?who)")}
        self.assertEqual(answers, {"carol", "emma"})

    def test_recursive_rule(self):
        answers = {answer["?who"].name for answer in self.engine.query("ancestor(alice, ?who)")}
        self.assertEqual(answers, {"bob", "carol", "diana", "emma"})

    def test_cycle_is_stopped(self):
        self.assertFalse(self.engine.entails("loop(alice)"))

    def test_repeated_variable_must_be_consistent(self):
        engine = BackwardChainer.from_strings(["same(alice, alice).", "same(alice, bob)."])
        answers = engine.query("same(?x, ?x)")
        self.assertEqual([{name: term.name for name, term in a.items()} for a in answers], [{"?x": "alice"}])

    def test_predicate_name_and_arity_must_match(self):
        left = parse_rule("likes(?x, tea).").head
        right = parse_rule("knows(alice, tea).").head
        self.assertIsNone(unify_predicates(left, right, {}))


if __name__ == "__main__":
    unittest.main()
