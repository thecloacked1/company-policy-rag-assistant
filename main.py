
from fastapi import FastAPI
from pydantic import BaseModel, Field

from rag import (
    load_documents,
    chunk_documents,
    search_chunks,
    model,
    SIMILARITY_THRESHOLD,
)

# Create the FastAPI application
app = FastAPI(
    title="Company Policy Q&A Assistant",
    description="Answers employee questions using company policy documents with citations.",
    version="1.0.0",
)

# Load and prepare the policy documents once when the API starts
documents = load_documents()
chunks = chunk_documents(documents)

if not chunks:
    raise RuntimeError("No policy sections found in the documents folder.")

texts = [chunk["content"] for chunk in chunks]
embeddings = model.encode(texts)


# Request format
class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)


# Citation format
class Citation(BaseModel):
    doc_id: str
    section: str
    quote: str


# Response format
class AskResponse(BaseModel):
    question: str
    answered: bool
    answer: str
    citations: list[Citation]


# Health-check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok"}


# Question-answering endpoint
@app.post("/ask", response_model=AskResponse)
def ask_question(request: QuestionRequest):

    # Search the policy sections
    results = search_chunks(
        request.question,
        chunks,
        embeddings,
        top_k=4,
    )

    # Refuse if no relevant section was found
    if not results or results[0]["score"] < SIMILARITY_THRESHOLD:
        return AskResponse(
            question=request.question,
            answered=False,
            answer="The provided company policy documents do not contain sufficient information to answer this question.",
            citations=[],
        )

    # Select the best matching policy section
    best = results[0]

    # Use the exact source section as the answer and citation
    return AskResponse(
        question=request.question,
        answered=True,
        answer=best["content"],
        citations=[
            Citation(
                doc_id=best["doc_id"],
                section=best["section"],
                quote=best["content"],
            )
        ],
    )
