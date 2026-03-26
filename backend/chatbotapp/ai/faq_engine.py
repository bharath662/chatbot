from chatbotapp.models import FAQ
from .preprocessor import preprocess
from .tfidf_model import TFIDFModel

class FAQEngine:

    def load_model(self):
        faqs = FAQ.objects.all()

        self.questions = [preprocess(f.question) for f in faqs]
        self.answers = [f.answer for f in faqs]

        self.model = TFIDFModel(self.questions)

    def query(self, text):

        self.load_model()  # reload FAQs from DB every query

        text = preprocess(text)

        scores = self.model.similarity(text)

        index = scores.argmax()

        return self.answers[index]

faq_engine = FAQEngine()