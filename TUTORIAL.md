# Tutorial: Building a Backward Chainer for FOL Horn Clauses

## 1. Forward versus backward chaining

Forward chaining is **data-driven**. It begins with known facts, repeatedly finds rules whose premises match those facts, and adds their conclusions. It is useful when the objective is to discover everything implied by a knowledge base.

Backward chaining is **goal-driven**. It begins with one query and asks what must be true for that query to hold. It is useful when only a specific conclusion needs to be checked.

## 2. Knowledge representation

This implementation represents knowledge using predicates and Horn rules.

```text
parent(alice, bob).
grandparent(?x, ?z) :- parent(?x, ?y), parent(?y, ?z).
```

A variable begins with `?`. A fact is represented internally as a rule with an empty body.

## 3. Unification

Unification finds variable bindings that make two predicates equal.

```text
Goal:      parent(alice, ?child)
Fact:      parent(alice, bob)
Binding:   ?child = bob
```

Unification fails when predicate names, arities, or constants conflict.

## 4. Recursive proof search

The central procedure receives a list of goals and a current substitution.

```text
prove_all(goals, substitution):
    if goals is empty:
        return substitution as a solution

    choose the first goal
    apply the current substitution

    for every fact or rule:
        rename the rule's variables
        unify the goal with the rule head
        if unification succeeds:
            prepend the rule body to the remaining goals
            recursively prove the new goal list
```

Prepending the body implements logical AND: every antecedent must be proven. Iterating through rules and yielding each successful path implements OR and backtracking: any matching rule may establish the goal.

## 5. Why standardizing apart matters

A rule may be used more than once during one proof. Its variables must be renamed each time. Otherwise, bindings from an earlier use could incorrectly affect a later use. The implementation adds a unique suffix to every variable during each rule invocation.

## 6. Cycle protection

Recursive rules can loop forever, for example:

```text
loop(?x) :- loop(?x).
```

The engine tracks active instantiated goals. If the same goal appears again on the current proof path, that branch is stopped.

## 7. Example trace

Query:

```text
grandparent(alice, carol)
```

Matching rule:

```text
grandparent(?x, ?z) :- parent(?x, ?y), parent(?y, ?z)
```

After unifying the head with the query:

```text
?x = alice
?z = carol
```

New subgoals:

```text
parent(alice, ?y)
parent(?y, carol)
```

The first subgoal matches `parent(alice, bob)`, giving `?y = bob`. The second then becomes `parent(bob, carol)`, which is a known fact. Therefore the original query succeeds.

## 8. Limitations and possible extensions

This project implements definite Horn clauses rather than every feature of first-order logic. Possible extensions include compound function terms, an occurs check, negation as failure, indexing rules by predicate, proof-tree output, memoization, and breadth-first search.
