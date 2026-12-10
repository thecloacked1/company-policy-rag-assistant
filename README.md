# Company Policy Q&A Assistant
### Retrieval-Augmented Generation (RAG) with Source Citations

## 1. Project Overview

This project implements a REST API that answers employee questions using a collection of company policy documents.

The assistant retrieves relevant sections from the supplied Markdown documents, evaluates their relevance to the employee's question, and returns an answer with source citations.

When the available documents do not contain sufficient information, the assistant refuses to answer rather than inventing a policy.

## 2. Technology Stack

- **Python** – application logic.
- **FastAPI** – REST API framework.
- **Sentence Transformers** – converts questions and policy sections into numerical embeddings.
- **all-MiniLM-L6-v2** – sentence embedding model.
- **NumPy** – cosine similarity calculations.
- **Uvicorn** – ASGI server.
- **Pydantic** – request and response validation.

## 3. Project Structure

```text
company-policy-assistant/
│
├── documents/
│   ├── 01_annual_leave_policy.md
│   ├── 02_sick_leave_policy.md
│   ├── 03_remote_and_hybrid_work_policy.md
│   ├── 04_business_travel_policy.md
│   ├── 05_expense_reimbursement_policy.md
│   ├── 06_it_equipment_and_security_policy.md
│   ├── 07_learning_and_development_policy.md
│   ├── 08_parental_leave_policy.md
│   ├── 09_code_of_conduct_gifts_policy.md
│   └── 10_working_hours_and_overtime_policy.md
│
├── main.py
├── rag.py
├── evaluate.py
├── requirements.txt
├── results.csv
└── README.md
```

## 4. How the RAG System Works

The application follows these steps:

1. **Document loading:** Reads the Markdown policy documents.
2. **Document chunking:** Splits each document into sections using its numbered Markdown headings.
3. **Embedding generation:** Converts each policy section into a vector using `all-MiniLM-L6-v2`.
4. **Question processing:** Converts the employee's question into an embedding.
5. **Hybrid retrieval:** Combines semantic similarity and keyword matching to rank relevant policy sections.
6. **Relevance evaluation:** Compares the best retrieval score against a minimum threshold.
7. **Answer and citation:** Returns the retrieved policy section and its source citation, or refuses when the match is insufficient.

## 5. Retrieval Configuration and Design Decisions

| Configuration | Value | Reason |
|---|---|---|
| Embedding model | all-MiniLM-L6-v2 | Lightweight semantic embedding model |
| Chunking strategy | Numbered policy sections | Preserves policy section boundaries and citation references |
| Retrieval method | Hybrid search | Combines semantic meaning and keyword overlap |
| Semantic weight | 60% | Prioritises conceptual relevance |
| Keyword weight | 40% | Helps retrieve exact policy terminology |
| Retrieval count | Top 4 | Keeps a small set of relevant candidates |
| Relevance threshold | 0.40 | Separates supported and unsupported questions in the supplied test set |

The hybrid score is calculated as:

`Hybrid Score = (0.6 × Semantic Similarity) + (0.4 × Keyword Score)`

The threshold was selected based on the supplied evaluation questions. It is a prototype threshold and should be validated against a larger, independently reviewed dataset before production use.

## 6. API Endpoints

### Health Check

`GET /health`

Example response:

```json
{
  "status": "ok"
}
```

### Ask a Question

`POST /ask`

Request:

```json
{
  "question": "How much paternity leave do I get?"
}
```

The response includes:

- `question`
- `answered`
- `answer`
- `citations`

Each citation contains:

- `doc_id`
- `section`
- `quote`

When the documents do not sufficiently support an answer, the API returns `answered: false` and an empty citations array.

## 7. Installation and Setup

### Requirements

- Python
- pip
- Internet connection for downloading the embedding model on first use

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the API

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

The port can be changed using Uvicorn's `--port` option.

## 8. Evaluation

The system was tested against the 15 supplied evaluation questions.

| Evaluation category | Expected | Passed |
|---|---:|---:|
| Supported questions | 12 | 12 |
| Unsupported questions | 3 | 3 |
| Total | 15 | 15 |

**Overall result: 15/15 passed.**

The evaluation script checks whether the system makes the expected answer/refusal decision and follows the citation-presence rules. It does not independently verify the factual correctness of every answer or the relevance of every citation. `results.csv` contains the recorded test results.

## 9. Limitations and Future Improvements

- Add more comprehensive factual and citation-quality evaluation.
- Improve retrieval with reranking and more advanced hybrid search.
- Support additional document formats such as PDF and DOCX.
- Add document versioning and metadata.
- Introduce authentication and access control.
- Improve answer generation while preserving strict source grounding.
- Validate the system against a larger dataset before production deployment.

## 10. Policy Document Note

The policy documents in this repository are the project's working document set. Where original source wording was not preserved, reconstructed policy text should be checked against the original supplied documents before treating it as authoritative.

## 11. Author

Developed as a practical Retrieval-Augmented Generation (RAG) engineering assignment.