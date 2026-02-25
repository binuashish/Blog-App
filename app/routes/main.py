from flask import Blueprint, render_template, request
from app.models.post import Post, Tag

main = Blueprint('main', __name__)

@main.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    tag_filter = request.args.get('tag', '')
    search = request.args.get('q', '').strip()

    query = Post.query.filter_by(status='published')

    if tag_filter:
        query = query.filter(Post.tags.any(name=tag_filter))
    if search:
        query = query.filter(Post.title.ilike(f'%{search}%'))

    posts = query.order_by(Post.created_at.desc()).paginate(page=page, per_page=6)
    tags = Tag.query.all()
    return render_template('main/index.html', posts=posts, tags=tags,
                           tag_filter=tag_filter, search=search)
