# Debug middleware: log POST to poll vote URL (agent instrumentation)
import json
import os
from django.utils import timezone


class DebugPollVoteLogMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # #region agent log
        if request.method == "POST":
            try:
                path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".cursor", "debug.log")
                with open(path, "a", encoding="utf-8") as f:
                    f.write(json.dumps({
                        "hypothesisId": "A",
                        "location": "config/debug_middleware",
                        "message": "POST reached server",
                        "data": {"path": request.path, "option": request.POST.get("option"), "has_csrf": bool(request.POST.get("csrfmiddlewaretoken")), "is_vote": "/vote/" in request.path},
                        "timestamp": timezone.now().isoformat()
                    }) + "\n")
            except Exception:
                pass
        # #endregion
        return self.get_response(request)
