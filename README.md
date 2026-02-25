# 📝 BlogMD — Flask Blogging Site with Markdown Support

A full-stack blogging platform built with Flask for a BTech CSE project.

## Features
- **3 Roles**: Admin, Author, Reader
- **Auth**: Register, Login, Logout, Edit Profile (Flask-Login + Bcrypt)
- **Post CRUD**: Create, Edit, Delete, Draft/Publish posts
- **Markdown Editor**: Live side-by-side preview (EasyMDE)
- **Tags**: Comma-separated tags with filter on homepage
- **Search**: Title-based search
- **Likes**: Toggle like/unlike on posts
- **Comments**: Add & delete comments
- **Pagination**: 6 posts per page
- **Admin Panel**: User management, role assignment, stats

## Tech Stack
| Layer | Tech |
|-------|------|
| Backend | Python + Flask |
| Database | SQLite via SQLAlchemy ORM |
| Auth | Flask-Login + Flask-Bcrypt |
| Markdown | `markdown` + `bleach` (sanitized HTML) |
| Frontend | Jinja2 + Bootstrap 5 + EasyMDE editor |

## Setup & Run

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
python run.py
```

Visit: **http://127.0.0.1:5000**

## Default Admin Login
| Field | Value |
|-------|-------|
| Email | admin@blog.com |
| Password | admin123 |

> ⚠️ Change in production!

## Project Structure
```
blog_app/
├── run.py
├── requirements.txt
├── .env
└── app/
    ├── __init__.py         # App factory
    ├── models/
    │   ├── user.py         # User model (admin/author/reader)
    │   └── post.py         # Post, Comment, Like, Tag models
    ├── routes/
    │   ├── auth.py         # Register, Login, Profile
    │   ├── main.py         # Homepage, search, tag filter
    │   ├── blog.py         # Post CRUD, comments, likes
    │   └── admin.py        # Admin dashboard
    └── templates/
        ├── base.html
        ├── auth/
        ├── blog/
        ├── admin/
        └── main/
```

## Role Access
| Feature             | Admin | Author | Reader |
|---------------------|-------|--------|--------|
| Read published posts| ✅    | ✅     | ✅     |
| Write posts         | ✅    | ✅     | ❌     |
| Edit own posts      | ✅    | ✅     | ❌     |
| Edit all posts      | ✅    | ❌     | ❌     |
| Comment & Like      | ✅    | ✅     | ✅     |
| Admin Dashboard     | ✅    | ❌     | ❌     |
