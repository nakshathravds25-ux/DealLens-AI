
import re

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ==================================================
# 1. EXTRACT TEXT FROM PDF
# ==================================================

def extract_pdf_text(pdf_file):
    """
    Extract text from a PDF page by page.
    Preserve page numbers for evidence references.
    """

    reader = PdfReader(pdf_file)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text()

        if text and text.strip():
            pages.append({
                "page": page_number,
                "text": text.strip()
            })

    return pages


# ==================================================
# 2. CREATE TEXT CHUNKS
# ==================================================

def create_chunks(pages, chunk_size=500, overlap=100):
    """
    Split PDF text into paragraph-based chunks.
    Preserve page numbers and overlapping context.
    """

    chunks = []

    for page in pages:

        page_number = page["page"]
        raw_text = page["text"]

        paragraphs = re.split(r"\n\s*\n", raw_text)

        paragraphs = [
            re.sub(r"\s+", " ", paragraph).strip()
            for paragraph in paragraphs
            if paragraph.strip()
        ]

        current_chunk = ""

        for paragraph in paragraphs:

            # Handle paragraphs larger than chunk size
            if len(paragraph) > chunk_size:

                if current_chunk.strip():
                    chunks.append({
                        "page": page_number,
                        "text": current_chunk.strip()
                    })

                    current_chunk = ""

                start = 0
                step = max(1, chunk_size - overlap)

                while start < len(paragraph):

                    chunk_text = paragraph[
                        start:start + chunk_size
                    ].strip()

                    if chunk_text:
                        chunks.append({
                            "page": page_number,
                            "text": chunk_text
                        })

                    start += step

                continue

            # Add paragraph to current chunk
            if len(current_chunk) + len(paragraph) + 1 <= chunk_size:

                current_chunk = (
                    current_chunk + " " + paragraph
                ).strip()

            else:

                if current_chunk.strip():
                    chunks.append({
                        "page": page_number,
                        "text": current_chunk.strip()
                    })

                previous_text = (
                    current_chunk[-overlap:]
                    if current_chunk else ""
                )

                current_chunk = (
                    previous_text + " " + paragraph
                ).strip()

        # Save remaining text
        if current_chunk.strip():
            chunks.append({
                "page": page_number,
                "text": current_chunk.strip()
            })

    return chunks


# ==================================================
# 3. RETRIEVE RELEVANT DOCUMENT PASSAGES
# ==================================================

def retrieve_relevant_chunks(question, chunks, top_k=3):
    """
    Retrieve relevant passages using TF-IDF
    and cosine similarity.
    """

    if not question.strip() or not chunks:
        return []

    documents = [
        chunk["text"] for chunk in chunks
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:

        document_vectors = vectorizer.fit_transform(
            documents
        )

        question_vector = vectorizer.transform(
            [question]
        )

    except ValueError:
        return []

    similarities = cosine_similarity(
        question_vector,
        document_vectors
    ).flatten()

    ranked_indices = similarities.argsort()[::-1]

    results = []

    for index in ranked_indices:

        score = float(similarities[index])

        if score <= 0:
            continue

        results.append({
            "page": chunks[index]["page"],
            "text": chunks[index]["text"],
            "score": round(score, 3)
        })

        if len(results) >= top_k:
            break

    return results


# ==================================================
# 4. GENERATE DOMAIN-AWARE EXTRACTIVE ANSWER
# ==================================================

def answer_question(question, chunks):
    """
    Generate an extractive answer using:
    - TF-IDF retrieval
    - Domain-aware keyword expansion
    - Sentence relevance scoring
    - Source page references

    No paid API or external LLM is used.
    """

    # Retrieve relevant passages
    results = retrieve_relevant_chunks(
        question,
        chunks,
        top_k=3
    )

    if not results:
        return {
            "answer": "No relevant information was found in the uploaded document.",
            "sources": []
        }

    # --------------------------------------------------
    # DOMAIN-AWARE KEYWORD EXPANSION
    # --------------------------------------------------

    question_lower = question.lower()

    expanded_terms = []

    if "operating expense" in question_lower:

        expanded_terms.extend([
            "employee-related expenditure",
            "recruitment",
            "salary revisions",
            "maintenance costs",
            "logistics costs"
        ])

    if "cash flow" in question_lower:

        expanded_terms.extend([
            "cash generation",
            "working capital",
            "cash position"
        ])

    if "debt" in question_lower:

        expanded_terms.extend([
            "borrowings",
            "loans",
            "debt obligations"
        ])

    expanded_question = (
        question + " " + " ".join(expanded_terms)
    )

    # --------------------------------------------------
    # EXTRACT SENTENCES FROM RETRIEVED PASSAGES
    # --------------------------------------------------

    sentences = []

    for result in results:

        passage_sentences = re.split(
            r"(?<=[.!?])\s+",
            result["text"]
        )

        for sentence in passage_sentences:

            sentence = sentence.strip()

            if len(sentence.split()) >= 4:

                sentences.append({
                    "text": sentence,
                    "page": result["page"]
                })

    if not sentences:
        return {
            "answer": "No complete sentences could be extracted.",
            "sources": results
        }

    # --------------------------------------------------
    # CALCULATE SENTENCE SIMILARITY
    # --------------------------------------------------

    sentence_texts = [
        item["text"] for item in sentences
    ]

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    try:

        sentence_vectors = vectorizer.fit_transform(
            sentence_texts
        )

        question_vector = vectorizer.transform(
            [expanded_question]
        )

        similarities = cosine_similarity(
            question_vector,
            sentence_vectors
        ).flatten()

    except ValueError:
        return {
            "answer": "Not enough matching information was found.",
            "sources": results
        }

    # --------------------------------------------------
    # RANK SENTENCES
    # --------------------------------------------------

    explanation_terms = {
        "because",
        "due",
        "recruitment",
        "salary",
        "maintenance",
        "logistics",
        "expenditure",
        "increased",
        "higher",
        "additional"
    }

    ranked_sentences = []

    for index, item in enumerate(sentences):

        words = set(
            re.findall(
                r"\b[a-z]+\b",
                item["text"].lower()
            )
        )

        explanation_score = len(
            words.intersection(explanation_terms)
        )

        final_score = (
            float(similarities[index])
            + 0.05 * explanation_score
        )

        ranked_sentences.append({
            "text": item["text"],
            "page": item["page"],
            "score": final_score
        })

    # Highest scoring sentence first
    ranked_sentences.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # --------------------------------------------------
    # SELECT BEST SUPPORTING SENTENCE
    # --------------------------------------------------

    if not ranked_sentences or ranked_sentences[0]["score"] <= 0:

        return {
            "answer": "No sufficiently relevant explanation was found.",
            "sources": results
        }

    best_sentence = ranked_sentences[0]

    answer = (
        f'{best_sentence["text"]} '
        f'(Source: Page {best_sentence["page"]})'
    )

    return {
        "answer": answer,
        "sources": results
    }
