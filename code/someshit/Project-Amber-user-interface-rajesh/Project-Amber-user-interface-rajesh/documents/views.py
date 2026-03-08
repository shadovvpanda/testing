from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.http import FileResponse, Http404
from .models import Document
from .forms import DocumentForm, DocumentAccessForm


def _documents_for_user(user):
    if not user.is_authenticated:
        return Document.objects.none()
    if user.is_staff:
        return Document.objects.all()
    from django.db.models import Q
    return Document.objects.filter(
        Q(access_level=Document.ACCESS_PUBLIC)
        | Q(allowed_users=user)
        | Q(allowed_groups__in=user.groups.all())
    ).distinct()


@login_required
def document_list(request):
    documents = _documents_for_user(request.user)
    category = request.GET.get("category", "").strip()
    if category:
        documents = documents.filter(category__iexact=category)
    categories = (
        Document.objects.values_list("category", flat=True)
        .distinct()
    )
    categories = sorted({c for c in categories if c})
    ctx = {"documents": documents, "categories": categories, "selected_category": category}
    if request.headers.get("HX-Request") == "true":
        return render(request, "documents/partials/document_list_fragment.html", ctx)
    return render(request, "documents/document_list.html", ctx)


@login_required
def document_detail(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if not document.user_can_access(request.user):
        raise Http404("You do not have access to this document.")
    if request.headers.get("HX-Request") == "true":
        return render(request, "documents/partials/document_detail_fragment.html", {"document": document})
    return render(request, "documents/document_detail.html", {"document": document})


@login_required
def document_download(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if not document.user_can_access(request.user):
        raise Http404("You do not have access to this document.")
    if not document.file:
        raise Http404("File not found")
    try:
        return FileResponse(
            document.file.open("rb"),
            as_attachment=True,
            filename=document.file.name.split("/")[-1],
        )
    except Exception:
        raise Http404("File not found")


@staff_member_required
def document_upload(request):
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.uploaded_by = request.user
            doc.save()
            form.save_m2m()
            messages.success(request, "Document uploaded.")
            return redirect("documents:detail", pk=doc.pk)
    else:
        form = DocumentForm()
    return render(request, "documents/document_form.html", {"form": form, "title": "Upload document"})


@staff_member_required
def document_edit(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            doc = form.save(commit=False)
            if not doc.file and document.file:
                doc.file = document.file
            doc.save()
            form.save_m2m()
            messages.success(request, "Document updated.")
            return redirect("documents:detail", pk=document.pk)
    else:
        form = DocumentForm(instance=document)
    return render(
        request,
        "documents/document_form.html",
        {"form": form, "document": document, "title": "Edit document"},
    )


@staff_member_required
def document_access(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        form = DocumentAccessForm(request.POST, instance=document)
        if form.is_valid():
            form.save()
            messages.success(request, "Access updated.")
            if request.headers.get("HX-Request"):
                return render(
                    request,
                    "documents/partials/access_form.html",
                    {"document": document, "form": DocumentAccessForm(instance=document)},
                )
            return redirect("documents:detail", pk=document.pk)
    else:
        form = DocumentAccessForm(instance=document)
    return render(
        request,
        "documents/document_access.html",
        {"document": document, "form": form},
    )


@staff_member_required
def document_delete(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        document.delete()
        messages.success(request, "Document deleted.")
        return redirect("documents:list")
    return render(request, "documents/document_confirm_delete.html", {"document": document})
