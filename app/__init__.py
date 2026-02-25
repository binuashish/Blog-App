from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from dotenv import load_dotenv
import os

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
bcrypt = Bcrypt()


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///blog.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    from app.routes.auth import auth
    from app.routes.main import main
    from app.routes.blog import blog
    from app.routes.admin import admin

    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(main)
    app.register_blueprint(blog, url_prefix='/blog')
    app.register_blueprint(admin, url_prefix='/admin')

    with app.app_context():
        db.create_all()
        # Seed default admin
        from app.models.user import User
        if not User.query.filter_by(role='admin').first():
            pw = bcrypt.generate_password_hash('admin123').decode('utf-8')
            db.session.add(User(username='admin', email='admin@blog.com', password=pw, role='admin'))
            db.session.commit()

    return app
