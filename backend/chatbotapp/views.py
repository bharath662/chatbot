from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .ai.faq_engine import faq_engine


@csrf_exempt
def chat(request):

    if request.method == "POST":

        data = json.loads(request.body)

        message = data.get("message", "")

        answer = faq_engine.query(message)

        return JsonResponse({
            "answer": answer
        })

    return JsonResponse({
        "message": "API is working. Use POST request with message."
    })