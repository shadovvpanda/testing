from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from .models import Topic, Thread, Reply
from .forms import TopicForm, ThreadForm, ReplyForm


@login_required
def topic_list(request):
    topics = Topic.objects.all()
    ctx = {"topics": topics}
    if request.headers.get("HX-Request") == "true":
        return render(request, "forum/partials/topic_list_fragment.html", ctx)
    return render(request, "forum/topic_list.html", ctx)


@login_required
def thread_list(request, slug):
    topic = get_object_or_404(Topic, slug=slug)
    threads = topic.threads.all()
    return render(
        request,
        "forum/thread_list.html",
        {"topic": topic, "threads": threads},
    )


@login_required
def thread_detail(request, topic_slug, thread_pk):
    topic = get_object_or_404(Topic, slug=topic_slug)
    thread = get_object_or_404(Thread, pk=thread_pk, topic=topic)
    replies = thread.replies.all()
    reply_form = ReplyForm()
    return render(
        request,
        "forum/thread_detail.html",
        {"topic": topic, "thread": thread, "replies": replies, "reply_form": reply_form},
    )


@login_required
def thread_create(request, slug):
    topic = get_object_or_404(Topic, slug=slug)
    if request.method == "POST":
        form = ThreadForm(request.POST)
        if form.is_valid():
            thread = form.save(commit=False)
            thread.topic = topic
            thread.author = request.user
            thread.save()
            messages.success(request, "Thread created.")
            return redirect("forum:thread_detail", topic_slug=slug, thread_pk=thread.pk)
    else:
        form = ThreadForm()
    return render(
        request,
        "forum/thread_form.html",
        {"form": form, "topic": topic, "title": "New thread"},
    )


@login_required
def reply_create(request, topic_slug, thread_pk):
    topic = get_object_or_404(Topic, slug=topic_slug)
    thread = get_object_or_404(Thread, pk=thread_pk, topic=topic)
    if thread.locked and not request.user.is_staff:
        messages.error(request, "This thread is locked.")
        return redirect("forum:thread_detail", topic_slug=topic_slug, thread_pk=thread_pk)
    if request.method == "POST":
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.thread = thread
            reply.author = request.user
            reply.save()
            messages.success(request, "Reply posted.")
            if request.headers.get("HX-Request"):
                return render(
                    request,
                    "forum/partials/reply_item.html",
                    {"reply": reply},
                )
            return redirect("forum:thread_detail", topic_slug=topic_slug, thread_pk=thread_pk)
    return redirect("forum:thread_detail", topic_slug=topic_slug, thread_pk=thread_pk)


@staff_member_required
def topic_create(request):
    if request.method == "POST":
        form = TopicForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Topic created.")
            return redirect("forum:topic_list")
    else:
        form = TopicForm()
    return render(request, "forum/topic_form.html", {"form": form, "title": "New topic"})


@staff_member_required
def topic_edit(request, slug):
    topic = get_object_or_404(Topic, slug=slug)
    if request.method == "POST":
        form = TopicForm(request.POST, instance=topic)
        if form.is_valid():
            form.save()
            messages.success(request, "Topic updated.")
            return redirect("forum:topic_list")
    else:
        form = TopicForm(instance=topic)
    return render(request, "forum/topic_form.html", {"form": form, "topic": topic, "title": "Edit topic"})


@staff_member_required
def thread_edit(request, topic_slug, thread_pk):
    topic = get_object_or_404(Topic, slug=topic_slug)
    thread = get_object_or_404(Thread, pk=thread_pk, topic=topic)
    if request.method == "POST":
        form = ThreadForm(request.POST, instance=thread)
        if form.is_valid():
            form.save()
            messages.success(request, "Thread updated.")
            return redirect("forum:thread_detail", topic_slug=topic_slug, thread_pk=thread.pk)
    else:
        form = ThreadForm(instance=thread)
    return render(
        request,
        "forum/thread_form.html",
        {"form": form, "topic": topic, "thread": thread, "title": "Edit thread"},
    )


@staff_member_required
def thread_delete(request, topic_slug, thread_pk):
    topic = get_object_or_404(Topic, slug=topic_slug)
    thread = get_object_or_404(Thread, pk=thread_pk, topic=topic)
    if request.method == "POST":
        thread.delete()
        messages.success(request, "Thread deleted.")
        return redirect("forum:thread_list", slug=topic_slug)
    return render(
        request,
        "forum/thread_confirm_delete.html",
        {"topic": topic, "thread": thread},
    )
