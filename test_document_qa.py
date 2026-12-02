
from ai.document_qa import (
    create_chunks,
    retrieve_relevant_chunks,
    answer_question
)

# Sample fictional annual report passages
pages = [
    {
        "page": 1,
        "text": """
        Northstar Components expanded its production
        capacity during 2025. The company invested in
        new manufacturing equipment and infrastructure.
        """
    },
    {
        "page": 2,
        "text": """
        Employee-related expenditure increased due to
        additional recruitment and salary revisions.
        Operating expenses increased during the year.
        """
    },
    {
        "page": 3,
        "text": """
        The company experienced negative operating
        cash flow in 2025. Management is reviewing
        working capital requirements and debt obligations.
        """
    }
]

chunks = create_chunks(pages)

question = "Why did operating expenses increase?"

results = retrieve_relevant_chunks(
    question,
    chunks
)

print("\n===== RETRIEVED EVIDENCE =====\n")

for result in results:

    print("Page:", result["page"])
    print("Similarity:", result["score"])
    print("Text:", result["text"])
    print("-" * 50)

response = answer_question(
    question,
    chunks
)

print("\n===== RESPONSE =====\n")
print(response["answer"])
