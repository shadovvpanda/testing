from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .models import Notice
from .forms import NoticeForm


@login_required
def notice_list(request):
    notices = Notice.objects.filter(status=Notice.PUBLISHED)
    ctx = {"notices": notices}
    if request.headers.get("HX-Request") == "true":
        return render(request, "notices/partials/notice_list_fragment.html", ctx)
    return render(request, "notices/notice_list.html", ctx)


@login_required
def notice_detail(request, pk):
    # Staff can view drafts (e.g. after create/edit); others only see published
    qs = Notice.objects.filter(pk=pk)
    if not request.user.is_staff:
        qs = qs.filter(status=Notice.PUBLISHED)
    notice = get_object_or_404(qs)
    return render(
        request,
        "notices/notice_detail.html",
        {"notice": notice},
    )


@staff_member_required
def notice_create(request):
    if request.method == "POST":
        form = NoticeForm(request.POST, request.FILES)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.author = request.user
            notice.save()
            messages.success(request, "Notice created.")
            return redirect("notices:detail", pk=notice.pk)
    else:
        form = NoticeForm()
    return render(request, "notices/notice_form.html", {"form": form, "title": "New notice"})


@staff_member_required
def notice_edit(request, pk):
    notice = get_object_or_404(Notice, pk=pk)
    if request.method == "POST":
        form = NoticeForm(request.POST, request.FILES, instance=notice)
        if form.is_valid():
            form.save()
            messages.success(request, "Notice updated.")
            return redirect("notices:detail", pk=notice.pk)
    else:
        form = NoticeForm(instance=notice)
    return render(
        request,
        "notices/notice_form.html",
        {"form": form, "notice": notice, "title": "Edit notice"},
    )


@staff_member_required
def notice_delete(request, pk):
    notice = get_object_or_404(Notice, pk=pk)
    if request.method == "POST":
        notice.delete()
        messages.success(request, "Notice deleted.")
        return redirect("notices:list")
    return render(request, "notices/notice_confirm_delete.html", {"notice": notice})

