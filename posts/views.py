
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta

from .models import (
    Post, Comment, Like, Follow, Notification,
    Story, StoryView, Bookmark, Message
)


@login_required
def home(request):
    following_ids = Follow.objects.filter(
        follower=request.user
    ).values_list("following_id", flat=True)

    posts = Post.objects.filter(
        Q(user=request.user) | Q(user_id__in=following_ids),
        is_reel=False
    ).select_related("user").prefetch_related(
        "comments", "likes"
    ).order_by("-created_at")

    stories = Story.objects.filter(
        created_at__gte=timezone.now() - timedelta(hours=24)
    ).select_related("user").order_by("-created_at")

    return render(request, "posts/home.html", {
        "posts": posts,
        "stories": stories,
    })


@login_required
def create_post(request):
    if request.method == "POST":
        caption = request.POST.get("caption", "").strip()
        image = request.FILES.get("image")
        video = request.FILES.get("video")
        is_reel = request.POST.get("is_reel") == "on"

        if not caption and not image and not video:
            messages.error(request, "Please add text, image or video.")
            return redirect("home")

        Post.objects.create(
            user=request.user,
            caption=caption,
            image=image,
            video=video,
            is_reel=is_reel
        )

        messages.success(request, "Post created successfully!")
        return redirect("home")

    return redirect("home")


@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    like, created = Like.objects.get_or_create(
        post=post,
        user=request.user
    )

    if not created:
        like.delete()
    elif post.user != request.user:
        Notification.objects.create(
            recipient=post.user,
            sender=request.user,
            notification_type="like",
            post=post
        )

    return redirect(request.META.get("HTTP_REFERER", "home"))


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == "POST":
        text = request.POST.get("text", "").strip()

        if text:
            Comment.objects.create(
                post=post,
                user=request.user,
                text=text
            )

            if post.user != request.user:
                Notification.objects.create(
                    recipient=post.user,
                    sender=request.user,
                    notification_type="comment",
                    post=post
                )

    return redirect(request.META.get("HTTP_REFERER", "home"))


@login_required
def profile(request, username):
    profile_user = get_object_or_404(User, username=username)

    posts = Post.objects.filter(
        user=profile_user,
        is_reel=False
    ).order_by("-created_at")

    followers_count = Follow.objects.filter(
        following=profile_user
    ).count()

    following_count = Follow.objects.filter(
        follower=profile_user
    ).count()

    is_following = Follow.objects.filter(
        follower=request.user,
        following=profile_user
    ).exists()

    return render(request, "accounts/profile.html", {
        "profile_user": profile_user,
        "posts": posts,
        "followers_count": followers_count,
        "following_count": following_count,
        "is_following": is_following,
    })


@login_required
def follow_user(request, username):
    target = get_object_or_404(User, username=username)

    if target == request.user:
        messages.error(request, "You cannot follow yourself.")
        return redirect("profile", username=username)

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=target
    )

    if created:
        Notification.objects.create(
            recipient=target,
            sender=request.user,
            notification_type="follow"
        )
    else:
        follow.delete()

    return redirect("profile", username=username)


@login_required
def notifications(request):
    items = Notification.objects.filter(
        recipient=request.user
    ).select_related("sender", "post").order_by("-created_at")

    items.filter(is_read=False).update(is_read=True)

    return render(request, "posts/notifications.html", {
        "notifications": items
    })


@login_required
def reels(request):
    items = Post.objects.filter(
        is_reel=True,
        video__gt=""
    ).select_related("user").order_by("-created_at")

    return render(request, "posts/reels.html", {
        "reels": items
    })


@login_required
def search_users(request):
    query = request.GET.get("q", "").strip()

    results = User.objects.none()

    if query:
        results = User.objects.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)
        ).exclude(id=request.user.id)

    return render(request, "posts/search.html", {
        "query": query,
        "results": results
    })


@login_required
def user_connections(request, username, connection_type):
    target = get_object_or_404(User, username=username)

    if connection_type == "followers":
        users = User.objects.filter(
            following__following=target
        ).distinct()
    else:
        users = User.objects.filter(
            followers__follower=target
        ).distinct()

    return render(request, "posts/connections.html", {
        "target": target,
        "users": users,
        "connection_type": connection_type
    })


@login_required
def create_story(request):
    if request.method == "POST":
        image = request.FILES.get("image")
        caption = request.POST.get("caption", "").strip()

        if not image:
            messages.error(request, "Please select a story image.")
            return redirect("home")

        Story.objects.create(
            user=request.user,
            image=image,
            caption=caption
        )

        messages.success(request, "Story uploaded!")
        return redirect("home")

    return render(request, "posts/create_story.html")


@login_required
def view_stories(request):
    stories = Story.objects.filter(
        created_at__gte=timezone.now() - timedelta(hours=24)
    ).select_related("user").order_by("-created_at")

    for story in stories:
        if story.user != request.user:
            StoryView.objects.get_or_create(
                story=story,
                user=request.user
            )

    return render(request, "posts/stories.html", {
        "stories": stories
    })


@login_required
def bookmarks(request):
    saved_posts = Bookmark.objects.filter(
        user=request.user
    ).select_related(
        "post",
        "post__user"
    ).prefetch_related(
        "post__comments",
        "post__likes"
    ).order_by("-created_at")

    return render(request, "posts/bookmarks.html", {
        "bookmarks": saved_posts
    })


@login_required
def toggle_bookmark(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    bookmark, created = Bookmark.objects.get_or_create(
        user=request.user,
        post=post
    )

    if created:
        messages.success(request, "Post saved!")
    else:
        bookmark.delete()
        messages.info(request, "Post removed from saved posts.")

    return redirect(request.META.get("HTTP_REFERER", "home"))


# UPDATED INBOX WITH UNREAD MESSAGE COUNT
@login_required
def inbox(request):
    messages_list = Message.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).select_related(
        "sender", "receiver"
    ).order_by("-created_at")

    conversations = {}

    for item in messages_list:
        other_user = (
            item.receiver if item.sender == request.user
            else item.sender
        )

        if other_user.id not in conversations:

            unread_count = Message.objects.filter(
                sender=other_user,
                receiver=request.user,
                is_read=False
            ).count()

            conversations[other_user.id] = {
                "user": other_user,
                "last_message": item,
                "unread_count": unread_count,
            }

    return render(request, "posts/inbox.html", {
        "conversations": list(conversations.values())
    })


@login_required
def conversation(request, username):
    other_user = get_object_or_404(User, username=username)

    conversation_messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).select_related(
        "sender", "receiver", "shared_post"
    ).order_by("created_at")

    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        shared_post_id = request.POST.get("shared_post")

        shared_post = None

        if shared_post_id:
            shared_post = Post.objects.filter(
                id=shared_post_id,
                user=request.user
            ).first()

        if text or shared_post:
            Message.objects.create(
                sender=request.user,
                receiver=other_user,
                text=text,
                shared_post=shared_post
            )

            return redirect("conversation", username=username)

    Message.objects.filter(
        sender=other_user,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)

    shareable_posts = Post.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "posts/conversation.html", {
        "other_user": other_user,
        "conversation_messages": conversation_messages,
        "shareable_posts": shareable_posts
    })


@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, "Access denied.")
        return redirect("home")

    return render(request, "posts/admin_dashboard.html", {
        "total_users": User.objects.count(),
        "total_posts": Post.objects.count(),
        "total_reels": Post.objects.filter(is_reel=True).count(),
        "total_comments": Comment.objects.count(),
        "total_messages": Message.objects.count(),
        "total_stories": Story.objects.count(),
    })
