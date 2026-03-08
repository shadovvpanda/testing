# project-amber

Building management app for a building under renovation: notices, FAQ, polls, notifications, forum, meetings with notes, document library with access control, and a simple RAG chatbot.

## Stack

- Django 5.x
- django-htmx
- django-environ
- django-unfold (admin theme)
- SQLite (dev)

## Setup

1. Create and activate a virtual environment (e.g. `python -m venv .venv`, then `.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on Unix).

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set `SECRET_KEY` (and optionally `DEBUG`):
   ```bash
   copy .env.example .env
   ```

4. Run migrations:
   ```bash
   python manage.py migrate
   ```

5. Create a superuser (building admin):
   ```bash
   python manage.py createsuperuser
   ```

6. Run the dev server:
   ```bash
   python manage.py runserver
   ```

Open http://127.0.0.1:8000/ and log in.

## Roles

Actions are restricted by role:

| Role | Django | Can do |
|------|--------|--------|
| **Superuser** | `is_superuser` | Django admin, full control; can manage content like staff |
| **Staff (building admin)** | `is_staff` | Create/edit/delete notices, FAQ, polls, meetings, documents, forum topics and threads; no Django admin unless also superuser |
| **Regular member** | authenticated, not staff | View all content; vote in polls; create forum threads and replies; view documents (by access); use chatbot; view meeting notes |

- Staff status is set in Django admin: edit a user and check **Staff status**. Only staff (and superusers) can create or edit content; regular members must not have staff status.
- Regular members can participate (e.g. vote in polls, post forum threads and replies) but cannot create or edit notices, FAQ, polls, meetings, documents, or forum topics.

## Apps

- **core** – Dashboard and auth
- **notices** – Building notices (list, detail, staff CRUD)
- **faq** – FAQ (list, detail, staff CRUD, category filter)
- **polls** – Polls and voting (HTMX for vote + results)
- **notifications** – In-app notifications (inbox, mark read)
- **forum** – Topics, threads, replies (HTMX for posting replies)
- **meetings** – Upcoming meetings and meeting notes (upload/view)
- **documents** – Document library with public/restricted access (users and groups)
- **chatbot** – Simple RAG over FAQ + notices (keyword retrieval)
