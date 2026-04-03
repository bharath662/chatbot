from .preprocessor import preprocess
from .tfidf_model import TFIDFModel
from pathlib import Path
import csv
import importlib


class FAQEngine:

    def load_model(self):
        # Prefer loading FAQs from backend/faq_dataset.csv if present
        csv_path = Path(__file__).parents[2] / 'faq_dataset.csv'

        questions = []
        answers = []

        if csv_path.exists():
            try:
                with open(csv_path, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for r in reader:
                        q = str(r.get('question') or '')
                        a = str(r.get('answer') or '')
                        if q and a:
                            questions.append(preprocess(q))
                            answers.append(a)
            except Exception:
                questions = []
                answers = []

        if not questions:
            try:
                FAQ = importlib.import_module('chatbotapp.models').FAQ
                faqs = FAQ.objects.all()
                questions = [preprocess(f.question) for f in faqs]
                answers = [f.answer for f in faqs]
            except Exception:
                questions = []
                answers = []

        self.questions = questions
        self.answers = answers
        self.model = TFIDFModel(self.questions)

    def query(self, text, threshold=0.3):
        self.load_model()

        text = preprocess(text)
        scores = self.model.similarity(text)

        index = int(scores.argmax())
        best_score = scores[index]

        # 🔥 Threshold check
        if best_score < threshold:
            return "Sorry, I couldn't find a relevant answer. Please try rephrasing your question."

        return self.answers[index]


faq_engine = FAQEngine()