from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .rag import answer


@login_required
def index(request):
    return render(request, "chatbot/index.html")


@login_required
def ask(request):
    if request.method != "POST":
        return render(request, "chatbot/index.html")
    q = request.POST.get("q", "").strip()
    if not q:
        results = []
        message = "Please enter a question."
    else:
        results = answer(q, top_k=5)
        message = f"Found {len(results)} relevant result(s)." if results else "No relevant results in the knowledge base. Try rephrasing or ask building staff."
    if request.headers.get("HX-Request"):
        return render(
            request,
            "chatbot/partials/answer.html",
            {"query": q, "results": results, "message": message},
        )
    return render(
        request,
        "chatbot/index.html",
        {"query": q, "results": results, "message": message},
    )
