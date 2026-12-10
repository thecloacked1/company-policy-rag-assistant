# Company Policy Q&A Assistant
## Technical Reflection: Failures, Improvements and Limitations

### 1. Overview

The Company Policy Q&A Assistant is a Retrieval-Augmented Generation (RAG) prototype built with Python, FastAPI, Sentence Transformers and NumPy.

It retrieves relevant sections from ten company policy documents and returns the retrieved policy text with source citations. When the best retrieval result does not meet the configured relevance threshold, the assistant refuses to answer.

The system was evaluated using the 15 supplied test questions, achieving 15/15 expected answer/refusal decisions.

### 2. Where the Assistant Can Fail

**A. Incorrect document retrieval**

The assistant can retrieve an incorrect policy section when two questions contain similar terminology or when an employee uses wording that differs significantly from the source document.

For example, a question about sick leave could potentially retrieve an annual leave section if the retrieval scores incorrectly rank it.

**B. Ambiguous questions**

Questions that lack important context may produce incomplete or misleading retrieval results.

For example, asking "How much leave do I get?" does not specify whether the employee means annual leave, sick leave or parental leave.

**C. Threshold-related errors**

The current similarity threshold is 0.40. A relevant section scoring below this threshold may be rejected, while an irrelevant section scoring above it may be accepted.

This creates two possible problems:

- False refusal: refusing a question that the documents actually answer.
- False acceptance: answering a question using an irrelevant policy section.

**D. Citation and answer quality**

The current implementation returns the retrieved policy section as the answer and citation quote. Although this preserves the original source text, it may return more information than the employee needs.

The automated evaluation checks citation presence but does not independently verify every citation's relevance or factual correctness.

### 3. Proposed Improvements

**A. Improve retrieval accuracy**

Introduce a reranking model, such as a cross-encoder, to evaluate the relationship between the employee's question and the retrieved policy sections more carefully.

**B. Improve document chunking**

Explore more flexible chunking strategies that preserve section headings and relevant context while handling documents with different structures.

**C. Improve answer generation**

Integrate a language model to generate concise, natural-language answers using only retrieved policy evidence.

The generated answer should retain citations and be checked against the supporting source text.

**D. Improve evaluation**

Expand the evaluation dataset beyond the initial 15 questions. Include:

- Paraphrased questions.
- Ambiguous questions.
- Questions requiring multiple policy sections.
- Questions containing incorrect assumptions.
- Questions that are not covered by the documents.

Evaluate retrieval accuracy, answer correctness, citation relevance and refusal quality separately.

**E. Improve document management**

Introduce document versioning, metadata, update detection and a re-indexing process when policies change.

### 4. Known Limitations

1. The current system uses a lightweight embedding model and a basic keyword-overlap method.
2. The retrieval threshold was calibrated using a small supplied test set and is not universally reliable.
3. Only the highest-ranked retrieved section is currently returned as the citation.
4. The application returns extracted policy text rather than generating a concise natural-language response.
5. The current evaluation does not independently establish factual correctness or citation quality.
6. The prototype does not yet include authentication, employee-specific permissions, or production monitoring.
7. The policy documents should be verified against the original supplied files before the system is treated as an authoritative company policy assistant.

### 5. Conclusion

This project demonstrates a functional retrieval-based policy question-answering API with source citations and unsupported-question refusal handling.

The 15/15 evaluation result demonstrates that the prototype made the expected answer/refusal decisions on the supplied test set. Further development should focus on improving retrieval reliability, citation validation, answer quality and evaluation coverage before production deployment.