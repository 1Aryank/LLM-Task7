# Task 8 – LangChain Logical Inference

## Overview

This project extends the backward-chaining inference engine from Task 7 by integrating LangChain.

The system performs the following steps:

1. User asks a natural language question.
2. LangChain retrieves relevant facts and rules from the knowledge base using BM25 retrieval.
3. The backward-chaining inference engine evaluates the logical query.
4. The program outputs:
   - Retrieved context
   - TRUE/FALSE result
   - Logical inference trace

## Project Files

- backward_chainer.py
- knowledge_base.py
- rag_retriever.py
- langchain_inference.py

## Running

```bash
python langchain_inference.py
```

Example output:

```
Question:
Is Alice the grandparent of Carol?

Retrieved Context:
...

Result:
True

Inference Trace:
Goal
↓
Rule
↓
Facts
↓
TRUE
```

This demonstrates how LangChain retrieval can be combined with symbolic reasoning.

