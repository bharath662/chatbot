
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


def _normalize(text):
    if not isinstance(text, str):
        return ""
    t = text.lower()
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"[\"'`“”‘’]", "", t)
    t = re.sub(r"[^\w\s]", " ", t)
    return t.strip()


class TFIDFModel:
    """TF-IDF retrieval with improved preprocessing and n-grams.

    Keeps the same public behavior but produces stronger vectors by:
    - normalizing text (lowercase, punctuation removal)
    - using word n-grams (1,2)
    - removing English stopwords
    - using sublinear_tf
    """

    def __init__(self, documents):
        # documents: iterable of text (answers / candidate responses)
        self.raw_documents = [str(d) for d in documents]
        self.documents = [_normalize(d) for d in self.raw_documents]
        self.vectorizer = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2),
            stop_words="english",
            sublinear_tf=True,
            max_df=0.95,
        )
        # matrix shape: (n_candidates, n_features)
        self.matrix = self.vectorizer.fit_transform(self.documents)

    def query_topk(self, query, k=5):
        q = _normalize(query)
        qv = self.vectorizer.transform([q])
        scores = linear_kernel(qv, self.matrix)[0]
        # return list of (idx, score) sorted desc
        topk_idx = scores.argsort()[::-1][:k]
        return [(int(i), float(scores[i])) for i in topk_idx]

    def similarity(self, query):
        # backward-compatible: return full score array
        q = _normalize(query)
        qv = self.vectorizer.transform([q])
        scores = linear_kernel(qv, self.matrix)[0]
        return scores

    def batch_similarity(self, queries):
        """Compute similarity matrix for a batch of queries against the candidate pool.

        Returns a numpy array shape (len(queries), n_candidates)
        """
        q_list = [_normalize(q) for q in queries]
        qv = self.vectorizer.transform(q_list)
        sims = linear_kernel(qv, self.matrix)
        return sims
