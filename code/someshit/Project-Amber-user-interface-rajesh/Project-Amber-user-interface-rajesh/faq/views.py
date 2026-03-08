from itertools import groupby

from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .models import FAQ
from .forms import FAQForm
from django.http import JsonResponse
from .models import FAQ, UserQuestion
from django.http import JsonResponse
from questions.models import MemberQuestion
from .services import generate_ai_answer




from .services import generate_ai_answer
from django.http import JsonResponse



@login_required
def faq_list(request):
    category = request.GET.get("category", "").strip()
    q = request.GET.get("q", "").strip()
    faqs = FAQ.objects.all()
    if category:
        # "General" is the display name for blank category; filter by empty string in DB
        if category == "General":
            faqs = faqs.filter(Q(category="") | Q(category__isnull=True))
        else:
            faqs = faqs.filter(category__iexact=category)
    if q:
        faqs = faqs.filter(
            Q(question__icontains=q) | Q(answer__icontains=q)
        )
    faqs = list(faqs)
    categories = FAQ.objects.values_list("category", flat=True).distinct()
    categories = sorted({c or "General" for c in categories})
    # Group FAQs by category (use "General" for blank), preserve order within category
    key_fn = lambda faq: (faq.category or "General", faq.order, faq.id)
    faqs_sorted = sorted(faqs, key=key_fn)
    faqs_by_category = []
    for cat_name, group in groupby(faqs_sorted, key=lambda faq: faq.category or "General"):
        faqs_by_category.append((cat_name, list(group)))
    popular_links = categories[:3]
    return render(
        request,
        "faq/faq_list.html",
        {
            "faqs": faqs,
            "categories": categories,
            "selected_category": category,
            "search_query": q,
            "faqs_by_category": faqs_by_category,
            "popular_links": popular_links,
        },
    )


@login_required
def faq_detail(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    return render(request, "faq/faq_detail.html", {"faq": faq})


@staff_member_required
def faq_create(request):
    if request.method == "POST":
        form = FAQForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "FAQ created.")
            return redirect("faq:list")
    else:
        form = FAQForm()
    return render(request, "faq/faq_form.html", {"form": form, "title": "New FAQ"})


@staff_member_required
def faq_edit(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    if request.method == "POST":
        form = FAQForm(request.POST, instance=faq)
        if form.is_valid():
            form.save()
            messages.success(request, "FAQ updated.")
            return redirect("faq:list")
    else:
        form = FAQForm(instance=faq)
    return render(
        request,
        "faq/faq_form.html",
        {"form": form, "faq": faq, "title": "Edit FAQ"},
    )


@staff_member_required
def faq_delete(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    if request.method == "POST":
        faq.delete()
        messages.success(request, "FAQ deleted.")
        return redirect("faq:list")
    return render(request, "faq/faq_confirm_delete.html", {"faq": faq})





def chatbot_api(request):
    if request.method == "POST":
        message = request.POST.get("message", "").strip()

        if not message:
            return JsonResponse({"reply": "Please type something."})

        # Save every question first
        member_question = MemberQuestion.objects.create(
            author=request.user if request.user.is_authenticated else None,
            question=message,
        )

        reply = generate_ai_answer(message)

        # If AI answered properly → return
        if reply.strip() != "OUT_OF_SCOPE":
            return JsonResponse({"reply": reply})

        # If OUT_OF_SCOPE → keep pending
        return JsonResponse({"reply": reply})

    return JsonResponse({"reply": "Invalid request."})

# def chatbot_api(request):
#     if request.method == "POST":
#         message = request.POST.get("message", "").strip()

#         if not message:
#             return JsonResponse({"reply": "Please type something."})

#         reply = generate_ai_answer(message)

#         # Optional: Save unknown questions if AI says not found
#         if "could not find" in reply.lower():
#             UserQuestion.objects.create(
#                 user=request.user if request.user.is_authenticated else None,
#                 question=message
#             )

#         return JsonResponse({"reply": reply})

#     return JsonResponse({"reply": "Invalid request."})