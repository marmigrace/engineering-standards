# Retrieval-augmented generation

How to build retrieval-augmented generation (RAG) that returns the right passages to the right people, resists poisoned content, and can be measured. General AI rules are in [AI development and agents](ai-development.md).

**Baseline control:** [BL-55](../baseline/index.md#bl-55-retrieval-access-control) (checked in review), with [BL-40](../baseline/index.md#bl-40-evaluate-before-changing) for evaluation.

## First, check you need retrieval

For a small, stable corpus that fits comfortably in the model's context, putting the whole corpus in the prompt with prompt caching can be simpler and more accurate than a retrieval pipeline. Measure both before building an index.

## Retrieval

- **Hybrid by default.** Combine vector search with keyword (BM25) search, merge with reciprocal rank fusion, then re-rank the top 20 to 50 candidates with a cross-encoder or the platform's semantic ranker, and pass the best 5 to 8 chunks to the model. Vector-only search misses exact terms such as error codes and product names.
- **Chunk by structure.** Split on headings, sections and tables rather than fixed character counts; a few hundred tokens with small overlap is a reasonable start. Keep the title, URL or path, section and date as metadata on every chunk.
- **Add context to chunks** when sections make little sense alone: prepend a one- or two-sentence summary of where the chunk sits in its document before embedding it (Anthropic's contextual retrieval).
- **Record the embedding model and version** on the index. Vectors from different models are not comparable; changing the model means re-indexing everything.

## Security

- **Filter by permission before ranking.** Store the security principals (group or tenant IDs) on every chunk and apply them as a mandatory filter in the query. Never fetch the top results and then drop the ones the user cannot see, and never ask the model to hide them: the first degrades results, the second leaks them (OWASP LLM08:2025).
- **Treat retrieved text as untrusted input.** It can carry instructions (indirect prompt injection). Delimit it clearly in the prompt, never let it grant permissions or trigger tools on its own, and ingest only from allow-listed sources, recording a content hash. Research such as PoisonedRAG shows a handful of crafted documents can steer answers in a large corpus.
- **Protect embeddings like the source text.** Embeddings can be partly inverted back to text. Keep tenants in separate indexes or strict partitions, encrypt at rest, and keep Restricted data out of shared indexes.
- **Delete properly.** Give every chunk a stable `source_document_id` and `content_hash` so an updated or deleted document removes all of its chunks, and log deletions.

## Evaluate retrieval and generation separately

Keep a small, versioned golden set in Git: 30 to 50 questions, each with the chunk IDs that should be retrieved and a reference answer. Run it on every change to chunking, embeddings, ranking or prompts.

- **Retrieval** (deterministic, no model cost): recall@k and mean reciprocal rank against the expected chunk IDs, in plain `pytest`.
- **Generation** (model-judged): faithfulness to the retrieved context, answer relevance and citation accuracy, with a tool such as Ragas or promptfoo. Judges are biased and noisy, so compare versions on the same set rather than reading one score as proof.

## A low-cost Azure stack

- **Azure AI Search (now Foundry IQ) Free tier:** 50 MB of storage, one free service per subscription, shared infrastructure and no managed identity for outbound access; Microsoft may delete an inactive free service ([try for free](https://learn.microsoft.com/azure/search/search-try-for-free)). Good for prototypes. Microsoft's pages disagree on semantic ranking: the try-for-free page says Free does not support it, while the [tier feature table](https://learn.microsoft.com/azure/search/search-sku-tier#feature-availability-by-tier) and [billing plans](https://learn.microsoft.com/azure/search/semantic-how-to-enable-disable#billing-plans) say it runs on Free with a monthly free request allowance, not recommended for large workloads. Do not rely on Free for semantic ranking; test it first, or use a paid tier. The Basic tier and the newer Serverless tier are billed; price them first.
- **PostgreSQL with pgvector:** run it locally in Docker for nothing, or on Azure Database for PostgreSQL Flexible Server on a burstable tier (check the free account offer; stop the server when idle). Hybrid search combines `tsvector` full-text search with an HNSW vector index.

## Sources

Read on 2026-12-09.

- OWASP [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).
- Microsoft [RAG solution design and evaluation guide](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide) and [Foundry IQ (Azure AI Search) free tier](https://learn.microsoft.com/en-us/azure/search/search-try-for-free).
- Anthropic, [Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) (September 2024).
- Zou et al., [PoisonedRAG](https://arxiv.org/abs/2402.07867) (2024).
- [Ragas](https://docs.ragas.io/) and [promptfoo](https://www.promptfoo.dev/docs/intro/) documentation; [pgvector](https://github.com/pgvector/pgvector).
