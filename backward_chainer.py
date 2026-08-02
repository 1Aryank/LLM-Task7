"""A small backward-chaining inference engine for first-order Horn clauses.

The engine supports:
- predicates such as parent(alice, bob)
- variables beginning with ? such as ?x
- facts and definite Horn rules
- unification, substitutions, AND-goals, backtracking, and cycle protection

It intentionally excludes negation, disjunction, equality, and function symbols to
keep the implementation focused and understandable.
"""

from __future__ import annotations

from dataclasses import dataclass
import itertools
import re
from typing import Dict, Iterable, Iterator, Mapping, Sequence, Tuple


@dataclass(frozen=True)
class Term:
    name: str

    @property
    def is_variable(self) -> bool:
        return self.name.startswith("?")

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class Predicate:
    name: str
    arguments: Tuple[Term, ...]

    def __str__(self) -> str:
        return f"{self.name}({', '.join(map(str, self.arguments))})"


@dataclass(frozen=True)
class Rule:
    head: Predicate
    body: Tuple[Predicate, ...] = ()

    def __str__(self) -> str:
        if not self.body:
            return f"{self.head}."
        return f"{self.head} :- {', '.join(map(str, self.body))}."


Substitution = Dict[str, Term]


_PREDICATE_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)\s*$")


def parse_predicate(text: str) -> Predicate:
    """Parse a predicate like ``parent(alice, ?x)``."""
    match = _PREDICATE_RE.match(text.strip())
    if not match:
        raise ValueError(f"Invalid predicate: {text!r}")
    name, raw_args = match.groups()
    args = tuple(Term(part.strip()) for part in raw_args.split(",") if part.strip())
    if not args:
        raise ValueError("Predicates must have at least one argument")
    return Predicate(name, args)


def parse_rule(text: str) -> Rule:
    """Parse either a fact or a Horn rule.

    Examples:
        ``parent(alice, bob).``
        ``grandparent(?x, ?z) :- parent(?x, ?y), parent(?y, ?z).``
    """
    cleaned = text.strip().removesuffix(".").strip()
    if ":-" not in cleaned:
        return Rule(parse_predicate(cleaned))

    head_text, body_text = cleaned.split(":-", 1)
    body_parts = _split_predicates(body_text)
    return Rule(parse_predicate(head_text), tuple(parse_predicate(p) for p in body_parts))


def _split_predicates(text: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    start = 0
    for index, char in enumerate(text):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("Unbalanced parentheses")
        elif char == "," and depth == 0:
            parts.append(text[start:index].strip())
            start = index + 1
    if depth != 0:
        raise ValueError("Unbalanced parentheses")
    parts.append(text[start:].strip())
    return [part for part in parts if part]


def walk(term: Term, substitution: Mapping[str, Term]) -> Term:
    """Follow a variable through a chain of substitutions."""
    seen: set[str] = set()
    while term.is_variable and term.name in substitution and term.name not in seen:
        seen.add(term.name)
        term = substitution[term.name]
    return term


def unify_terms(left: Term, right: Term, substitution: Substitution) -> Substitution | None:
    """Unify two terms, returning an extended substitution or ``None``."""
    left = walk(left, substitution)
    right = walk(right, substitution)

    if left == right:
        return substitution

    result = dict(substitution)
    if left.is_variable:
        result[left.name] = right
        return result
    if right.is_variable:
        result[right.name] = left
        return result
    return None


def unify_predicates(
    left: Predicate, right: Predicate, substitution: Substitution
) -> Substitution | None:
    """Unify two predicates if their names and arities agree."""
    if left.name != right.name or len(left.arguments) != len(right.arguments):
        return None

    result = dict(substitution)
    for left_term, right_term in zip(left.arguments, right.arguments):
        unified = unify_terms(left_term, right_term, result)
        if unified is None:
            return None
        result = unified
    return result


def substitute_term(term: Term, substitution: Mapping[str, Term]) -> Term:
    return walk(term, substitution)


def substitute_predicate(predicate: Predicate, substitution: Mapping[str, Term]) -> Predicate:
    return Predicate(
        predicate.name,
        tuple(substitute_term(argument, substitution) for argument in predicate.arguments),
    )


class BackwardChainer:
    """Depth-first, goal-directed backward chaining over Horn clauses."""

    def __init__(self, rules: Iterable[Rule]):
        self.rules = tuple(rules)
        self._counter = itertools.count()

    @classmethod
    def from_strings(cls, clauses: Iterable[str]) -> "BackwardChainer":
        return cls(parse_rule(clause) for clause in clauses)

    def query(self, goal: Predicate | str) -> list[Substitution]:
        """Return all substitutions that prove ``goal``.

        For a ground goal, success is represented by ``[{}]`` and failure by ``[]``.
        For a goal containing variables, only bindings for the original query
        variables are returned.
        """
        parsed_goal = parse_predicate(goal) if isinstance(goal, str) else goal
        query_variables = [arg.name for arg in parsed_goal.arguments if arg.is_variable]
        solutions = []
        seen_solutions: set[tuple[tuple[str, str], ...]] = set()

        for substitution in self._prove_all((parsed_goal,), {}, frozenset()):
            projected = {
                variable: walk(Term(variable), substitution)
                for variable in query_variables
                if walk(Term(variable), substitution).name != variable
            }
            key = tuple(sorted((name, term.name) for name, term in projected.items()))
            if key not in seen_solutions:
                seen_solutions.add(key)
                solutions.append(projected)
        return solutions

    def entails(self, goal: Predicate | str) -> bool:
        return bool(self.query(goal))

    def _prove_all(
        self,
        goals: Sequence[Predicate],
        substitution: Substitution,
        active_goals: frozenset[str],
    ) -> Iterator[Substitution]:
        if not goals:
            yield substitution
            return

        first = substitute_predicate(goals[0], substitution)
        rest = tuple(goals[1:])
        signature = str(first)

        # Prevent direct and indirect infinite recursion on the same instantiated goal.
        if signature in active_goals:
            return
        next_active = active_goals | {signature}

        for rule in self.rules:
            renamed = self._standardize_apart(rule)
            unified = unify_predicates(first, renamed.head, substitution)
            if unified is None:
                continue

            new_goals = renamed.body + rest
            yield from self._prove_all(new_goals, unified, next_active)

    def _standardize_apart(self, rule: Rule) -> Rule:
        """Rename every variable in a rule invocation to a fresh variable."""
        suffix = next(self._counter)
        mapping: dict[str, Term] = {}

        def rename_term(term: Term) -> Term:
            if not term.is_variable:
                return term
            if term.name not in mapping:
                mapping[term.name] = Term(f"{term.name}__{suffix}")
            return mapping[term.name]

        def rename_predicate(predicate: Predicate) -> Predicate:
            return Predicate(predicate.name, tuple(rename_term(a) for a in predicate.arguments))

        return Rule(rename_predicate(rule.head), tuple(rename_predicate(p) for p in rule.body))
