
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class TFIDFModel:
    def __init__(self,documents):
        self.vectorizer=TfidfVectorizer()
        self.matrix=self.vectorizer.fit_transform(documents)

    def similarity(self,query):
        q=self.vectorizer.transform([query])
        scores=cosine_similarity(q,self.matrix)
        return scores[0]
