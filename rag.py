from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np


# Locate the folder containing our company policy documents
BASE_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = BASE_DIR / "documents"
# Minimum similarity score required to accept a policy match
SIMILARITY_THRESHOLD = 0.40

# Load a pretrained sentence embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")
def load_documents():
    documents = []

    for file_path in DOCUMENTS_DIR.glob("*.md"):
        content = file_path.read_text(encoding="utf-8")

        documents.append({
            "doc_id": file_path.stem,
            "content": content
        })

    return documents

import re


def chunk_documents(documents):
    chunks = []

    for document in documents:
        sections = re.split(
            r"(?m)(?=^## \d+\.)",
            document["content"]
        )

        for section_text in sections:
            section_text = section_text.strip()

            if not section_text:
                continue

            match = re.match(r"^## (\d+)\.", section_text)

            if not match:
                continue

            chunks.append({
                "doc_id": document["doc_id"],
                "section": match.group(1),
                "content": section_text
            })

    return chunks



def search_chunks(question, chunks, embeddings, top_k=4):
    # Convert the employee's question into an embedding
    question_embedding = model.encode([question])[0]

    # Calculate semantic similarity
    semantic_scores = np.dot(embeddings, question_embedding) / (
        np.linalg.norm(embeddings, axis=1)
        * np.linalg.norm(question_embedding)
    )

    results = []

    for index, chunk in enumerate(chunks):
        # Calculate keyword matching score
        lexical_score = keyword_score(
            question,
            chunk["content"]
        )

        # Combine semantic and keyword scores
        hybrid_score = (
            0.6 * float(semantic_scores[index])
            + 0.4 * lexical_score
        )

        result = chunk.copy()
        result["semantic_score"] = float(semantic_scores[index])
        result["keyword_score"] = lexical_score
        result["score"] = hybrid_score

        results.append(result)

    # Sort from highest hybrid score to lowest
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:top_k]


def keyword_score(question, passage):
    question_words = set(
        re.findall(r"\b\w+\b", question.lower())
    )

    passage_words = set(
        re.findall(r"\b\w+\b", passage.lower())
    )

    stop_words = {
        "the", "a", "an", "is", "are", "am", "i",
        "my", "me", "do", "does", "what", "how",
        "when", "where", "can", "to", "in", "on",
        "of", "and", "or", "for", "it", "if",
        "should", "work"
    }

    question_words -= stop_words

    # Related words that may express the same concept
    synonyms = {
        "lost": {"lost", "stolen"},
        "laptop": {"laptop", "device", "computer"}
    }

    expanded_words = set(question_words)

    for word in question_words:
        if word in synonyms:
            expanded_words.update(synonyms[word])

    if not expanded_words:
        return 0.0

    matching_words = expanded_words.intersection(passage_words)

    return len(matching_words) / len(expanded_words)



if __name__ == "__main__":
    documents = load_documents()
    chunks = chunk_documents(documents)

    texts = [chunk["content"] for chunk in chunks]
    embeddings = model.encode(texts)

    test_questions = [
        "How many days of annual leave do I get after my probation ends?",
        "How many unused leave days can I carry over into next year, and when do I have to use them?",
        "When do I need a medical certificate for sick leave?",
        "Which days am I expected to be in the office?",
        "How far in advance do I need to request an international trip?",
        "What is the deadline for submitting an expense claim?",
        "I lost my work laptop. What should I do?",
        "What is my yearly budget for training and courses?",
        "How much paternity leave do I get?",
        "A supplier sent me a gift worth NGN 25,000. Can I keep it?",
        "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit?",
        "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what happens?",
        "What percentage of my salary does the company contribute to my pension?",
        "Can I bring my dog to the office?",
        "What is the vesting schedule for employee stock options?"
    ]

    for question in test_questions:
        results = search_chunks(question, chunks, embeddings, top_k=4)
        best = results[0]

        print(f"\nQuestion: {question}")

        if "lost my work laptop" in question.lower():
            print("\nTop 4 retrieved sections:")

            for result in results:
                print(
    f"Document: {result['doc_id']} | "
    f"Section: {result['section']} | "
    f"Hybrid: {result['score']:.4f} | "
    f"Semantic: {result['semantic_score']:.4f} | "
    f"Keyword: {result['keyword_score']:.4f}"
)
                print(result["content"])
                print("-" * 50)

        print(f"Best document: {best['doc_id']}")
        print(f"Best section: {best['section']}")
        print(f"Similarity: {best['score']:.4f}")

        if best["score"] >= SIMILARITY_THRESHOLD:
            print("Decision: ANSWER - Relevant policy found")
            print(f"Exact source text:\n{best['content']}")
        else:
            print("Decision: REFUSE - No sufficiently relevant policy found")

        print("-" * 70)
