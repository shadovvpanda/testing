"""
Simple RAG: retrieve relevant FAQ and Notice content via keyword overlap.
No vector DB or LLM for MVP.
"""
from django.apps import apps


def get_documents():
    """Collect FAQ and Notice content as (text, source_label) tuples."""
    docs = []
    FAQ = apps.get_model("faq", "FAQ")
    Notice = apps.get_model("notices", "Notice")
    for faq in FAQ.objects.all():
        text = f"Q: {faq.question}\nA: {faq.answer}"
        docs.append((text, f"FAQ: {faq.question[:50]}..."))
    from django.utils.html import strip_tags
    for notice in Notice.objects.filter(status=Notice.PUBLISHED):
        body_text = strip_tags(notice.body)
        text = f"{notice.title}\n{body_text}"
        docs.append((text, f"Notice: {notice.title}"))
    return docs


def _keyword_score(query, text):
    """Simple keyword overlap score: count of query words found in text (case-insensitive)."""
    q_words = set(w.lower() for w in query.split() if len(w) > 1)
    t_lower = text.lower()
    return sum(1 for w in q_words if w in t_lower)


def search(query, top_k=5):
    """
    Return top_k most relevant (text, source_label) by keyword overlap.
    """
    if not query or not query.strip():
        return []
    docs = get_documents()
    scored = [( _keyword_score(query.strip(), text), text, source) for text, source in docs ]
    scored.sort(key=lambda x: -x[0])
    return [(text, source) for score, text, source in scored if score > 0][:top_k]


def answer(query, top_k=5):
    """
    Return a list of relevant snippets for the query.
    Each item: {"text": str, "source": str}
    """
    results = search(query, top_k=top_k)
    return [{"text": text, "source": source} for text, source in results]
