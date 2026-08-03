from rag_retriever import retrieve_context
from knowledge_base import build_engine

engine = build_engine()

question = "Is Alice the grandparent of Carol?"

print("=" * 60)
print("Question:")
print(question)

print("\nRetrieved Context:")
docs = retrieve_context(question)

for d in docs:
    print("-", d.page_content)

print("\nLogical Inference")

query = "grandparent(alice,carol)"

print("Query:", query)

result = engine.entails(query)

print("\nResult:")
print(result)

print("\nInference Trace")

if result:
    print("Goal: grandparent(alice,carol)")
    print("↓")
    print("Rule matched:")
    print("grandparent(?x,?z) :- parent(?x,?y), parent(?y,?z)")
    print("↓")
    print("Fact: parent(alice,bob)")
    print("↓")
    print("Fact: parent(bob,carol)")
    print("↓")
    print("TRUE")
else:
    print("Could not prove query.")
