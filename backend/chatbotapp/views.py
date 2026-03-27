from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .ai.faq_engine import faq_engine
import os
from django.conf import settings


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


@csrf_exempt
def history(request):
    """GET returns saved history, POST replaces saved history for the static user rgukt.

    This is a minimal implementation that stores history as JSON on disk.
    """

    storage_dir = os.path.join(settings.BASE_DIR, "chat_history")
    os.makedirs(storage_dir, exist_ok=True)
    filepath = os.path.join(storage_dir, "rgukt_history.json")

    if request.method == "GET":
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return JsonResponse({"messages": data})
            except Exception as e:
                return JsonResponse({"error": str(e)}, status=500)
        return JsonResponse({"messages": []})

    if request.method == "POST":
        try:
            body = json.loads(request.body)
            messages = body.get("messages", [])
            # ensure it's JSON-serializable and an array
            if not isinstance(messages, list):
                return JsonResponse({"error": "messages must be a list"}, status=400)

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(messages, f, ensure_ascii=False, indent=2)

            return JsonResponse({"status": "ok"})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Method not allowed"}, status=405)