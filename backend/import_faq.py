import csv
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "chatbot.settings")
django.setup()

from chatbotapp.models import FAQ

with open("faq_dataset.csv", encoding="utf-8") as f:
    reader = csv.reader(f)

    next(reader)  # skip header

    for row in reader:

        question = row[1]   # second column
        answer = row[2]     # third column

        FAQ.objects.create(
            question=question,
            answer=answer
        )

print("Dataset imported successfully")