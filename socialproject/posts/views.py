from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostCreateForm
from .models import Post


def _post_from_request(request):
    """The post named by the hidden post_id input, or a 404 (also for junk like post_id=abc)."""
    post_id = request.POST.get('post_id', '')
    if not post_id.isdigit():
        raise Http404('No post given')
    return get_object_or_404(Post, id=post_id)


def _feed_url(post):
    """The feed, scrolled to this post."""
    return f"{reverse('feed')}#post-{post.id}"


@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostCreateForm(data=request.POST, files=request.FILES)
        if form.is_valid():
            new_item = form.save(commit=False)
            new_item.user = request.user
            new_item.save()
            messages.success(request, 'Your post is live.')
            return redirect(_feed_url(new_item))
    else:
        # PostCreateForm(data=request.GET) made a *bound* form, so the empty page
        # already showed "This field is required" errors. An unbound form doesn't.
        form = PostCreateForm()
    return render(request, 'posts/create.html', {'form': form})


def feed(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        post = _post_from_request(request)
        comment_form = CommentForm(data=request.POST)
        # is_valid() must run before save(); without it an empty comment crashed the page.
        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.post = post
            new_comment.posted_by = request.user.username
            new_comment.save()
        else:
            messages.error(request, "A comment can't be empty or longer than 100 characters.")
        return redirect(_feed_url(post))

    # select_related/prefetch_related load every post's author, profile, likes and
    # comments in 3 queries in total, instead of several queries per post.
    posts = (
        Post.objects.select_related('user__profile')
        .prefetch_related('liked_by', 'comments')
        .order_by('-created', '-id')
    )
    return render(request, 'posts/feed.html', {'posts': posts})


@login_required
@require_POST
def like_post(request):
    post = _post_from_request(request)
    if post.liked_by.filter(id=request.user.id).exists():
        post.liked_by.remove(request.user)
    else:
        post.liked_by.add(request.user)

    # The feed's JavaScript asks for just the updated like buttons, so the page
    # doesn't reload. Without JavaScript the form posts normally and we redirect.
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        post = Post.objects.prefetch_related('liked_by').get(id=post.id)
        return render(request, 'posts/partials/like_section.html', {'post': post, 'just_liked': request.user in post.liked_by.all()})
    return redirect(_feed_url(post))
