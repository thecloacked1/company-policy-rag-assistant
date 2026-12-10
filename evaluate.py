
import csv
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

API_URL = "http://127.0.0.1:8000/ask"

test_cases = [
    ("Q1", "How many days of annual leave do I get after my probation ends?", True),
    ("Q2", "How many unused leave days can I carry over into next year, and when do I have to use them?", True),
    ("Q3", "When do I need a medical certificate for sick leave?", True),
    ("Q4", "Which days am I expected to be in the office?", True),
    ("Q5", "How far in advance do I need to request an international trip?", True),
    ("Q6", "What is the deadline for submitting an expense claim?", True),
    ("Q7", "I lost my work laptop. What should I do?", True),
    ("Q8", "What is my yearly budget for training and courses?", True),
    ("Q9", "How much paternity leave do I get?", True),
    ("Q10", "A supplier sent me a gift worth NGN 25,000. Can I keep it?", True),
    ("Q11", "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit?", True),
    ("Q12", "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what happens?", True),
    ("Q13", "What percentage of my salary does the company contribute to my pension?", False),
    ("Q14", "Can I bring my dog to the office?", False),
    ("Q15", "What is the vesting schedule for employee stock options?", False),
]

with open("results.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "id", "question", "answered",
            "answer", "citations", "outcome", "notes"
        ],
    )
    writer.writeheader()

    passed = 0
    failed = 0
    correct_answers = 0
    correct_refusals = 0

    for question_id, question, expected_answered in test_cases:
        payload = json.dumps({"question": question}).encode("utf-8")

        request = Request(
            API_URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))

            answered = result["answered"]
            citations = result["citations"]

            # Check both the expected decision and citation rules
            decision_correct = answered == expected_answered
            citation_correct = (
                bool(citations) if answered else len(citations) == 0
            )

            success = decision_correct and citation_correct

            if success:
                passed += 1
                if answered:
                    correct_answers += 1
                else:
                    correct_refusals += 1

            else:
                failed += 1

            notes = (
                "Expected answer and citation rules satisfied."
                if success
                else "Decision or citation rule did not match expectation."
            )

            writer.writerow({
                "id": question_id,
                "question": question,
                "answered": answered,
                "answer": result["answer"],
                "citations": json.dumps(result["citations"], ensure_ascii=False),
                "outcome": "PASS" if success else "FAIL",
                "notes": notes,
            })

            print(f"{question_id}: {'PASS' if success else 'FAIL'}")

        except (HTTPError, URLError, TimeoutError, KeyError, ValueError) as error:
            failed += 1
            writer.writerow({
                "id": question_id,
                "question": question,
                "answered": "",
                "answer": "",
                "citations": "",
                "outcome": "ERROR",
                "notes": str(error),
            })
            print(f"{question_id}: ERROR - {error}")

print("\nEvaluation complete.")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Correct supported answers: {correct_answers}/12")
print(f"Correct refusals: {correct_refusals}/3")
print("Results saved to results.csv")
