# Local LLM and knowledge subsystem

## Purpose

Generative AI is an optional assistant for prompt generation, research summarization, structured interpretation, targeted correction prompts, post-match summaries, operator guidance, help/FAQ and operational incident explanations. It is not the source of truth for calculations, probabilities, settlements or permissions.

## Runtime

Initial candidate: Ollama in its own CPU-only Docker container. Do not expose GPU, install NVIDIA Container Toolkit, change Windows drivers, install CUDA Toolkit or modify Windows services. The owner has a Quadro P1000 4 GB, driver 555.99 and 16 GB RAM; CPU-only is the safe initial path. Keep resource limits and model unload/idle controls. Initial model experiments: small Qwen3.5 0.8B and 2B candidates; choose based on actual latency, memory and structured-output tests. Larger models are optional and may be unsuitable.

## Provider abstraction

Define a provider interface; Ollama initial implementation, llama.cpp future alternative and remote provider only after separate commercial approval. If provider is offline, deterministic prompt templates, rules and structured explanations must continue to function.

## Structured output and tool access

Use strict JSON Schema/Pydantic contracts. Tools are allowlisted, least-privilege and audited. No unrestricted SQL, shell, filesystem writes, code modification, secrets, risk-limit changes, migrations or live betting submissions. The backend validates every tool request and performs authorization.

## Knowledge retrieval

Start with versioned Markdown/help documents, source registry, PostgreSQL structured data and full-text search. Add embeddings/pgvector only when semantic retrieval is justified and tested. Cite internal source records where practical; never invent source evidence.

## Model independence

Prediction, model training, scoring, market evaluation and core operations must never wait on or import LLM runtime libraries in the critical execution path. LLM failures are isolated and observable.

## Privacy

Local model requests remain local. Disable cloud fallback for the initial local service. Do not send user datasets or private operational records to external AI providers without explicit owner authorization.
