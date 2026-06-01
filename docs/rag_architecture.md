# RAG architecture

The starter RAG implementation uses local markdown documents and token overlap search.

Production options:

1. Azure AI Search
2. PostgreSQL with pgvector
3. Databricks Vector Search
4. Elasticsearch
5. OpenSearch
6. Fabric OneLake plus vector index

Recommended controls:

1. Source citation
2. Document approval workflow
3. Access control
4. Freshness metadata
5. Response grounding checks
6. Unsafe advice guardrails
