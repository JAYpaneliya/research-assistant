# src/query_decomposer.py
"""
Simple, rules-based Query Decomposer.

This lightweight decomposer does NOT call any external LLM.
It produces 1-3 search queries from the user's question by:
 - returning the original question
 - splitting into sentences (if multi-sentence)
 - producing a short "keyword" query from the most important words

"""
import re

# small English stopword list — extend if needed
STOPWORDS = {
    "the","is","in","and","to","a","an","of","for","on","with","by","that",
    "this","are","as","be","it","from","or","which","was","will","can","have",
    "has","i","we","you","they","their","our"
}

class QueryDecomposer:
    def __init__(self):
        pass

    def decompose(self, question: str):
        """
        Returns a list of search queries (strings).
        Basic strategy:
          1) return original question
          2) if the question has multiple sentences, add each as a query
          3) generate a compact keyword query (top non-stopwords)
        """
        if not question or not question.strip():
            return []

        q = question.strip()

        queries = []
        # 1) original question
        queries.append(q)

        # 2) split into sentences (if it makes sense)
        # split by . ? ! or newline
        sentences = [s.strip() for s in re.split(r'[.?!\n]+', q) if s.strip()]
        # if there are multiple sentences, add them (up to 3)
        if len(sentences) > 1:
            for s in sentences[:3]:
                if s not in queries:
                    queries.append(s)

        # 3) keyword-based short query
        words = re.findall(r"[A-Za-z0-9']+", q.lower())
        keywords = [w for w in words if w not in STOPWORDS and len(w) > 2]
        # take up to 6 keywords preserving order and uniqueness
        seen = set()
        short_keywords = []
        for w in keywords:
            if w not in seen:
                seen.add(w)
                short_keywords.append(w)
            if len(short_keywords) >= 6:
                break

        if short_keywords:
            keyword_query = " ".join(short_keywords)
            if keyword_query not in queries:
                queries.append(keyword_query)

        # Limit to max 5 queries to avoid excessive searching
        return queries[:5]
