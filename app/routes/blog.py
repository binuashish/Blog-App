from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models.post import Post, Comment, Like, Tag
import markdown
import bleach
import re
from functools import wraps
from datetime import datetime

blog = Blueprint('blog', __name__)

ALLOWED_TAGS = list(bleach.sanitizer.ALLOWED_TAGS) + [
    'p','h1','h2','h3','h4','h5','h6','pre','code','blockquote',
    'ul','ol','li','strong','em','a','img','hr','br','table','thead','tbody','tr','th','td'
]
ALLOWED_ATTRS = {**bleach.sanitizer.ALLOWED_ATTRIBUTES, 'a': ['href','title'], 'img': ['src','alt']}

def render_md(text):
    html = markdown.markdown(text, extensions=['fenced_code','tables','nl2br'])
    return bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)

def make_slug(title):
    slug = re.sub(r'[^\w\s-]', '', title.lower())
    slug = re.sub(r'[\s_-]+', '-', slug).strip('-')
    base, count = slug, 1
    while Post.query.filter_by(slug=slug).first():
        slug = f'{base}-{count}'; count += 1
    return slug

def author_or_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role not in ['author', 'admin']:
            abort(403)
        return f(*args, **kwargs)
    return decorated


# ── Read single post ──────────────────────────────────────────────────────────
@blog.route('/<slug>')
def view_post(slug):
    post = Post.query.filter_by(slug=slug).first_or_404()
    if post.status == 'draft' and (not current_user.is_authenticated or
       (current_user.id != post.author_id and current_user.role != 'admin')):
        abort(403)

    body_html = render_md(post.body_md)
    user_liked = False
    if current_user.is_authenticated:
        user_liked = Like.query.filter_by(post_id=post.id, user_id=current_user.id).first() is not None
    return render_template('blog/view_post.html', post=post, body_html=body_html, user_liked=user_liked)


# ── My Posts ──────────────────────────────────────────────────────────────────
@blog.route('/my/posts')
@login_required
@author_or_admin
def my_posts():
    if current_user.role == 'admin':
        posts = Post.query.order_by(Post.created_at.desc()).all()
    else:
        posts = Post.query.filter_by(author_id=current_user.id).order_by(Post.created_at.desc()).all()
    return render_template('blog/my_posts.html', posts=posts)


# ── Create Post ───────────────────────────────────────────────────────────────
@blog.route('/new', methods=['GET', 'POST'])
@login_required
@author_or_admin
def new_post():
    if request.method == 'POST':
        title   = request.form['title'].strip()
        body_md = request.form['body_md'].strip()
        status  = request.form.get('status', 'draft')
        tag_str = request.form.get('tags', '')

        if not title or not body_md:
            flash('Title and content are required.', 'danger')
            return render_template('blog/new_post.html')

        slug = make_slug(title)
        post = Post(title=title, slug=slug, body_md=body_md,
                    status=status, author_id=current_user.id)

        for tag_name in [t.strip() for t in tag_str.split(',') if t.strip()]:
            tag = Tag.query.filter_by(name=tag_name).first() or Tag(name=tag_name)
            post.tags.append(tag)

        db.session.add(post)
        db.session.commit()
        flash('Post created!', 'success')
        return redirect(url_for('blog.view_post', slug=post.slug))

    return render_template('blog/new_post.html')


# ── Edit Post ─────────────────────────────────────────────────────────────────
@blog.route('/<int:post_id>/edit', methods=['GET', 'POST'])
@login_required
@author_or_admin
def edit_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id and current_user.role != 'admin':
        abort(403)

    if request.method == 'POST':
        post.title   = request.form['title'].strip()
        post.body_md = request.form['body_md'].strip()
        post.status  = request.form.get('status', 'draft')
        post.updated_at = datetime.utcnow()

        tag_str = request.form.get('tags', '')
        post.tags.clear()
        for tag_name in [t.strip() for t in tag_str.split(',') if t.strip()]:
            tag = Tag.query.filter_by(name=tag_name).first() or Tag(name=tag_name)
            post.tags.append(tag)

        db.session.commit()
        flash('Post updated!', 'success')
        return redirect(url_for('blog.view_post', slug=post.slug))

    return render_template('blog/edit_post.html', post=post)


# ── Delete Post ───────────────────────────────────────────────────────────────
@blog.route('/<int:post_id>/delete', methods=['POST'])
@login_required
@author_or_admin
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author_id != current_user.id and current_user.role != 'admin':
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash('Post deleted.', 'info')
    return redirect(url_for('blog.my_posts'))


# ── Comment ───────────────────────────────────────────────────────────────────
@blog.route('/<int:post_id>/comment', methods=['POST'])
@login_required
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    body = request.form.get('body', '').strip()
    if body:
        db.session.add(Comment(body=body, post_id=post.id, user_id=current_user.id))
        db.session.commit()
        flash('Comment added!', 'success')
    return redirect(url_for('blog.view_post', slug=post.slug))


@blog.route('/comment/<int:comment_id>/delete', methods=['POST'])
@login_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    if comment.user_id != current_user.id and current_user.role != 'admin':
        abort(403)
    post_slug = comment.post.slug
    db.session.delete(comment)
    db.session.commit()
    flash('Comment deleted.', 'info')
    return redirect(url_for('blog.view_post', slug=post_slug))


# ── Like / Unlike ─────────────────────────────────────────────────────────────
@blog.route('/<int:post_id>/like', methods=['POST'])
@login_required
def toggle_like(post_id):
    post = Post.query.get_or_404(post_id)
    existing = Like.query.filter_by(post_id=post_id, user_id=current_user.id).first()
    if existing:
        db.session.delete(existing)
    else:
        db.session.add(Like(post_id=post_id, user_id=current_user.id))
    db.session.commit()
    return redirect(url_for('blog.view_post', slug=post.slug))
