"""Local LangChain BM25 retriever for logical facts and rules."""

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from knowledge_base import FACTS_FILE, RULES_FILE, read_clauses


def create_documents():
    documents = []

    for fact in read_clauses(FACTS_FILE):
        documents.append(
            Document(
                page_content=f"FACT: {fact}",
                metadata={
                    "type": "fact",
                    "clause": fact,
                },
            )
        )

    for rule in read_clauses(RULES_FILE):
        documents.append(
            Document(
                page_content=f"RULE: {rule}",
                metadata={
                    "type": "rule",
                    "clause": rule,
                },
            )
        )

    return documents


def build_retriever(k=8):
    retriever = BM25Retriever.from_documents(create_documents())
    retriever.k = k
    return retriever


def retrieve_context(question, k=8):
    retriever = build_retriever(k)
    return retriever.invoke(question)


if __name__ == "__main__":
    question = "Is Alice the grandparent of Carol?"

    print("Question:")
    print(question)
    print("\nRetrieved context:")

    documents = retrieve_context(question)

    for number, document in enumerate(documents, start=1):
        print(f"{number}. {document.page_content}")
