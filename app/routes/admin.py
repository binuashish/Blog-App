from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from app import db
from app.models.user import User
from app.models.post import Post, Comment
from functools import wraps

admin = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated


@admin.route('/dashboard')
@login_required
@admin_required
def dashboard():
    return render_template('admin/dashboard.html',
        total_users=User.query.count(),
        total_posts=Post.query.count(),
        total_comments=Comment.query.count(),
        users=User.query.order_by(User.created_at.desc()).all()
    )


@admin.route('/user/<int:user_id>/role', methods=['POST'])
@login_required
@admin_required
def change_role(user_id):
    user = User.query.get_or_404(user_id)
    role = request.form.get('role')
    if role in ['reader', 'author', 'admin']:
        user.role = role
        db.session.commit()
        flash(f'{user.username} is now a {role}.', 'success')
    return redirect(url_for('admin.dashboard'))


@admin.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash("Can't delete yourself.", 'danger')
    else:
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.username} deleted.', 'info')
    return redirect(url_for('admin.dashboard'))
