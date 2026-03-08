from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import MemberQuestion
from .forms import MemberQuestionForm


@login_required
def ask(request):
    if request.method == "POST":
        form = MemberQuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.author = request.user
            question.status = MemberQuestion.PENDING
            question.save()
            messages.success(request, "Your question has been submitted. We'll get back to you soon.")
            return redirect("questions:ask")
    else:
        form = MemberQuestionForm()
    return render(request, "questions/ask.html", {"form": form})
