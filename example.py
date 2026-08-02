from backward_chainer import BackwardChainer

knowledge_base = BackwardChainer.from_strings(
    [
        "parent(alice, bob).",
        "parent(bob, carol).",
        "parent(alice, diana).",
        "parent(diana, emma).",
        "grandparent(?x, ?z) :- parent(?x, ?y), parent(?y, ?z).",
        "ancestor(?x, ?y) :- parent(?x, ?y).",
        "ancestor(?x, ?z) :- parent(?x, ?y), ancestor(?y, ?z).",
    ]
)

print("Is Alice Carol's grandparent?", knowledge_base.entails("grandparent(alice, carol)"))
print("Alice's grandchildren:", knowledge_base.query("grandparent(alice, ?who)"))
print("Alice's descendants:", knowledge_base.query("ancestor(alice, ?who)"))
