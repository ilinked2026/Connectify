from django.urls import path
from . import views

urlpatterns = [
    # Home and posts
    path("", views.home, name="home"),
    path("create/", views.create_post, name="create_post"),
    path("like/<int:post_id>/", views.like_post, name="like_post"),
    path("comment/<int:post_id>/", views.add_comment, name="add_comment"),

    # Profile and connections
    path("profile/<str:username>/", views.profile, name="profile"),
    path("follow/<str:username>/", views.follow_user, name="follow_user"),
    path("connections/<str:username>/<str:connection_type>/",
         views.user_connections, name="connections"),

    # Notifications and search
    path("notifications/", views.notifications, name="notifications"),
    path("search/", views.search_users, name="search"),

    # Reels
    path("reels/", views.reels, name="reels"),

    # Stories
    path("story/create/", views.create_story, name="create_story"),
    path("stories/", views.view_stories, name="stories"),

    # Bookmarks
    path("bookmarks/", views.bookmarks, name="bookmarks"),
    path("bookmark/<int:post_id>/", views.toggle_bookmark,
         name="toggle_bookmark"),

    # Direct messages
    path("messages/", views.inbox, name="inbox"),
    path("messages/<str:username>/", views.conversation,
         name="conversation"),

    # Admin dashboard
    path("dashboard/", views.admin_dashboard, name="admin_dashboard"),
]