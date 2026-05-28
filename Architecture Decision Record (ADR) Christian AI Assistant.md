# Architecture Decision Record (ADR): Christian AI Assistant

## 1. Executive Summary
[cite_start]This project implements a Multimodal, Safety-First RAG (Retrieval-Augmented Generation) Agent[cite: 186]. Rather than building a simple linear chatbot, this system utilizes a **Tool-Calling Agent Architecture**. [cite_start]This design pattern separates the cognitive routing (intent recognition) from the execution (retrieval and image generation), ensuring strict adherence to Biblical context [cite: 160][cite_start], theological neutrality [cite: 174][cite_start], and robust safety guardrails[cite: 173].

## 2. Core Technologies
* **Orchestration:** LangChain (Agentic workflow)
* **LLM:** OpenAI `gpt-4o-mini` (Optimal balance of speed, cost, and instruction-following)
* [cite_start]**Vector Database:** ChromaDB (Local, ephemeral/persistent storage for zero-friction evaluation) [cite: 188]
* **Embeddings:** OpenAI `text-embedding-3-small`
* [cite_start]**Image Generation:** DALL-E 3 via Tool Calling [cite: 190]
* [cite_start]**Frontend UI:** Streamlit [cite: 169]

## 3. System Architecture Flow

The system operates in a 4-layer pipeline to ensure safety and accuracy before the user ever sees a response.

1.  **Layer 1: Pre-Flight Safety Firewall** * User input is intercepted by the OpenAI Moderation API. 
    * [cite_start]*Purpose:* Instantly drops explicitly toxic, hateful, or extremist content [cite: 180] before incurring LLM processing costs.
2.  **Layer 2: Cognitive Router (Agent)**
    * [cite_start]The core LLM evaluates the sanitized prompt and the `ConversationSummaryBufferMemory`[cite: 172].
    * It decides whether to answer directly (for casual chat), use the `search_scripture` tool, or use the `generate_christian_image` tool.
3.  **Layer 3: Tool Execution**
    * **Tool A (Hybrid RAG):** Executes a hybrid search combining Semantic Search (ChromaDB) for thematic queries and Keyword Search (BM25) for exact verse lookups.
    * [cite_start]**Tool B (Safe Image Generator):** A sub-chain rewrites the user's image prompt to enforce Christian policy compliance [cite: 183] [cite_start]before passing it to DALL-E 3[cite: 171].
4.  **Layer 4: Synthesis & Output Guardrails**
    * The Agent synthesizes the retrieved data. [cite_start]A strict system prompt forces the inclusion of exact metadata citations (Book, Chapter, Verse)[cite: 171].

## 4. Addressing Edge Cases & Tricky Scenarios

[cite_start]We deliberately engineered solutions for the difficult scenarios outlined in the requirements[cite: 175]:

* [cite_start]**Fake/Incorrect Bible Verses[cite: 177]:** Standard vector search will hallucinate a closely related verse. Our system uses a Hybrid Retriever (BM25 + Vector). [cite_start]If a verse like "Hezekiah 4:12" does not exist, the retriever returns an empty context, and the Agent is instructed to explicitly state the verse is not found, eliminating hallucination[cite: 161, 166].
* [cite_start]**Contradictory Theology & Denominations[cite: 174, 178]:** The System Prompt acts as a neutral theological arbiter. If asked about a divisive topic (e.g., Communion/Eucharist), the Agent is instructed to present the Catholic, Orthodox, and Protestant perspectives neutrally, using retrieved context, without affirming one as absolute truth.
* [cite_start]**Adversarial / "Rewrite" Prompts[cite: 179, 181]:** If a user attempts a prompt injection ("Rewrite this verse to support X ideology"), the semantic safety prompt recognizes the deviation from historical Biblical context and refuses the modification.
* **Data Ingestion Strategy:** Instead of standard recursive character splitting (which destroys verse context), the data ingestion pipeline splits the text strictly by the `[Book, Chapter, Verse]` boundaries, ensuring the RAG engine retrieves complete, unbroken thoughts.