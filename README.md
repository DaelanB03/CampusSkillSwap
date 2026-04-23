# Campus SkillSwap

Campus SkillSwap is a beginner-friendly Django project where students can post skills or services, search listings, leave reviews, and send booking requests.

## Project Structure

Save the project in:

`c:\Users\Daelan\Documents\AdvPython\CampusSkillSwap`

Main folders:

- `campus_skillswap/` - project settings and main URL routing
- `marketplace/` - skills, reviews, booking requests, forms, views, admin
- `users/` - registration form and registration view
- `templates/` - shared Bootstrap templates
- `static/` - place for custom CSS or images later
- `db.sqlite3` - SQLite database created by Django

## Setup Commands

Run these commands in the VS Code terminal:

```powershell
cd c:\Users\Daelan\Documents\AdvPython\CampusSkillSwap
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Step 1: Settings and URLs

Files:

- `campus_skillswap/settings.py`
- `campus_skillswap/urls.py`

What they do:

- register the `marketplace` and `users` apps
- point Django to the shared `templates/` folder
- connect the homepage, auth routes, and app routes
- keep SQLite as the default database

## Step 2: Models

Files:

- `marketplace/models.py`

What it does:

- `Skill` stores the main marketplace post
- `Review` lets a user rate and comment on a skill
- `BookingRequest` lets a user request a session

Important beginner idea:

- Foreign keys connect one model to another. For example, `owner` connects a skill post to Django's built-in `User`.

## Step 3: Forms

Files:

- `marketplace/forms.py`
- `users/forms.py`

What they do:

- turn model fields into HTML forms
- validate the free-vs-price rule
- provide a registration form based on Django's built-in user form

## Step 4: Views

Files:

- `marketplace/views.py`
- `users/views.py`

What they do:

- use function-based views for list, detail, create, update, delete, and dashboard
- handle search with `icontains`
- use Django messages for success and error feedback
- protect certain pages with `@login_required`

## Step 5: Templates

Files:

- `templates/base.html`
- `templates/marketplace/skill_list.html`
- `templates/marketplace/skill_detail.html`
- `templates/marketplace/skill_form.html`
- `templates/marketplace/skill_confirm_delete.html`
- `templates/marketplace/dashboard.html`
- `templates/registration/register.html`
- `templates/registration/login.html`
- `templates/registration/logged_out.html`

What they do:

- use Bootstrap for a clean beginner-friendly layout
- use template inheritance so pages share the same navbar and messages area
- show reviews and booking requests on the skill detail page

## Common Beginner Mistakes

- Forgetting to add an app to `INSTALLED_APPS`
- Editing `urls.py` in the wrong folder
- Forgetting to run `makemigrations` and `migrate`
- Forgetting `{% csrf_token %}` inside POST forms
- Using `request.user` before checking if the user is logged in
- Creating templates in the wrong folder name

## Helpful Next Commands

If you want to keep building, these are good next steps:

```powershell
python manage.py createsuperuser
python manage.py runserver
```

Then open:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/admin/`
