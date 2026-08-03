# LLM Task 8 Deliverable

## Overview

This project integrates LangChain with the backward-chaining inference engine created in Task 7.

A Prolog-style knowledge base containing logical facts and rules was created. LangChain retrieves relevant rules and facts using BM25 retrieval before the symbolic reasoning engine evaluates the logical query.

The backward chainer determines whether the query is true or false and produces a logical inference trace showing the reasoning process.

## Tests

The following queries were tested:

- grandparent(alice,carol)
- ancestor(alice,carol)
- sibling(bob,diana)
- family(alice,eric)

The system successfully retrieved relevant context using LangChain and evaluated each query through backward chaining.

## Output

Each execution prints:

- Natural language question
- Retrieved context
- Logical query
- TRUE/FALSE answer
- Logical inference trace

## GitHub Repository

https://github.com/1Aryank/LLM-Task7
