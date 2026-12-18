import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

_DAILY_RENT_QUERY = re.compile(
    r"\b(?:daily|per\s+day|each\s+day|one\s+day|day's)\b", re.IGNORECASE
)
_RENT_QUERY = re.compile(r"\b(?:rent|rental|lease)\b", re.IGNORECASE)


def make_chunks(text, max_chars=1400, overlap=180):
    text = re.sub(r"[ \t]+", " ", text)
    paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
    chunks, current = [], ""
    for p in paragraphs:
        if len(current) + len(p) > max_chars and current:
            chunks.append(current)
            current = current[-overlap:] + "\n" + p
        else:
            current = (current + "\n" + p).strip()
    if current:
        chunks.append(current)
    return chunks

def retrieve_chunks(question, chunks, top_k=4):
    if not chunks:
        return []
    query = question
    if _DAILY_RENT_QUERY.search(question) and _RENT_QUERY.search(question):
        query += " monthly rent per month rental amount"
    corpus = [query] + chunks
    matrix = TfidfVectorizer(stop_words="english").fit_transform(corpus)
    scores = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    ranked = scores.argsort()[::-1][:top_k]
    return [{"label": f"Passage {i+1}", "text": chunks[idx], "score": float(scores[idx])}
            for i, idx in enumerate(ranked) if scores[idx] > 0]
