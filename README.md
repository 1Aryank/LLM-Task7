---

# Task 8

This project was extended using LangChain.

The system retrieves relevant facts and rules from a knowledge base using BM25 retrieval and passes the query to the backward-chaining logical inference engine.

Output includes:

- Retrieved context
- Logical query
- TRUE/FALSE result
- Inference trace# First-Order Logic Backward Chaining

This repository contains a small backward-chaining inference engine written from scratch in Python. It works on a practical subset of first-order logic: **definite Horn clauses**.

## What the engine supports

- Facts: `parent(alice, bob).`
- Variables: names beginning with `?`, such as `?x`
- Rules: `grandparent(?x, ?z) :- parent(?x, ?y), parent(?y, ?z).`
- Unification and substitution
- Multiple antecedents (logical AND)
- Recursive rules
- Backtracking to return multiple answers
- Standardizing variables apart
- Basic cycle detection

The project does not implement negation, disjunction, equality, function symbols, or full theorem proving for arbitrary FOL formulas. It implements the Horn-clause subset commonly used by Prolog-style rule systems.

## How backward chaining works

Backward chaining begins with a query instead of deriving every possible conclusion. For a goal such as `grandparent(alice, carol)`, the engine:

1. Looks for a fact whose predicate unifies with the goal.
2. If that does not prove the goal, looks for a rule whose head unifies with it.
3. Applies the resulting variable bindings to the rule body.
4. Treats each predicate in the body as a new subgoal.
5. Recursively proves all subgoals, backtracking when one path fails.

This is goal-directed: unrelated facts and rules are not explored unless they can help prove the current query.

## Run the example

```bash
python example.py
```

Expected output:

```text
Is Alice Carol's grandparent? True
Alice's grandchildren: [{'?who': Term(name='carol')}, {'?who': Term(name='emma')}]
Alice's descendants: ...
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

The tests cover direct facts, failed queries, multi-step rules, variable-answer queries, recursion, repeated-variable consistency, predicate mismatch, and cycle protection.

## File structure

- `backward_chainer.py` — parser, data structures, unification, and inference engine
- `example.py` — family-tree demonstration
- `tests/test_backward_chainer.py` — unit tests
- `TUTORIAL.md` — explanation of the algorithm
- `DELIVERABLE.md` — one-page implementation write-up

## Sources used for background

- MIT 6.034, *Forward and Backward Chaining Notes*
- UCSC CSE 240 Assignment 4, especially its backward-chaining exercises
- GeeksforGeeks comparison of forward and backward chaining
