from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .ai.faq_engine import faq_engine
import os
from django.conf import settings


def _sanitize_sessions_file(filepath: str):
    """If the file contains an array of session objects with `id` fields,
    normalize the `id` to be a numeric timestamp string. Returns True if
    changes were made.
    """
    try:
        if not os.path.exists(filepath):
            return False
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list) or len(data) == 0:
            return False
        changed = False
        now = int(os.path.getmtime(filepath) * 1000) or int(__import__('time').time() * 1000)
        out = []
        for i, s in enumerate(data):
            if isinstance(s, dict) and 'id' in s:
                id_str = str(s.get('id') or '')
                try:
                    n = int(id_str)
                    if n <= 0:
                        raise ValueError()
                    out.append({**s, 'id': str(n)})
                except Exception:
                    changed = True
                    out.append({**s, 'id': str(now + i)})
            else:
                out.append(s)
        if changed:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(out, f, ensure_ascii=False, indent=2)
        return changed
    except Exception:
        return False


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
        # sanitize file if it contains session objects
        _sanitize_sessions_file(filepath)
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