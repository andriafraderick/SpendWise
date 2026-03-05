# 💸 SpendWise – Personal Expense Tracker

A full-featured Django expense tracker with bold, colorful UI, Chart.js + D3.js visualizations, multi-user auth, budgets, and category management.

---

## 🚀 Local Setup

```bash
pip install -r requirements.txt
python manage.py makemigrations tracker
python manage.py makemigrations accounts
python manage.py migrate
python manage.py runserver
```
Open `http://127.0.0.1:8000/` — SQLite is used automatically when no `DATABASE_URL` env var is set.

---

## ☁️ Deploy to Render (Free)

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "initial commit"
# Create a repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/spendwise.git
git push -u origin main
```

### Step 2 — Create PostgreSQL Database on Render
1. Go to [render.com](https://render.com) → **New → PostgreSQL**
2. Name: `spendwise-db` | Plan: **Free** → **Create Database**
3. Copy the **Internal Database URL** (starts with `postgres://`)

### Step 3 — Create Web Service on Render
1. **New → Web Service** → connect your GitHub repo
2. Fill in these fields:

| Field | Value |
|-------|-------|
| **Runtime** | Python 3 |
| **Build Command** | `./build.sh` |
| **Start Command** | `gunicorn expense_tracker.wsgi:application` |
| **Plan** | Free |

### Step 4 — Set Environment Variables
In the web service → **Environment** tab, add:

| Key | Value |
|-----|-------|
| `SECRET_KEY` | any long random string (e.g. use [djecrety.ir](https://djecrety.ir)) |
| `DEBUG` | `False` |
| `DATABASE_URL` | paste the Internal Database URL from Step 2 |

### Step 5 — Deploy
Click **Deploy**. Render will:
- Run `pip install -r requirements.txt`
- Run `python manage.py collectstatic`
- Run `python manage.py migrate`
- Start the app with gunicorn

Your app will be live at `https://spendwise-xxxx.onrender.com` 🎉

> **Note:** On Render's free tier, the service spins down after 15 minutes of inactivity. First request after sleep takes ~30 seconds to wake up.

---

## ⚙️ Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | ✅ Production | Django secret key |
| `DEBUG` | ✅ Production | Set to `False` in prod |
| `DATABASE_URL` | ✅ Production | PostgreSQL connection string from Render |
| `RENDER_EXTERNAL_HOSTNAME` | Auto-set | Render sets this automatically |

---

## 📁 Project Structure

```
expense_tracker/
├── manage.py
├── requirements.txt        # Django, gunicorn, psycopg2, whitenoise
├── build.sh                # Render build script
├── render.yaml             # Optional: Render IaC config
├── runtime.txt             # Python 3.11
├── .gitignore
├── expense_tracker/        # Django project config
│   ├── settings.py         # Production-ready (env vars, whitenoise, dj-database-url)
│   ├── urls.py
│   └── wsgi.py
├── tracker/                # Main app
│   ├── models.py           # Transaction, Category, Budget
│   ├── views.py            # All views + API endpoints
│   ├── urls.py
│   └── admin.py
├── accounts/               # Auth app
│   ├── views.py
│   └── urls.py
└── templates/
    ├── base.html
    ├── accounts/
    │   ├── login.html
    │   └── register.html
    └── tracker/
        ├── dashboard.html
        ├── transactions.html
        ├── add_transaction.html
        ├── edit_transaction.html
        ├── categories.html
        └── budgets.html
```

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 4.2 |
| Database | SQLite (local) / PostgreSQL (Render) |
| DB Config | dj-database-url |
| Static Files | WhiteNoise |
| WSGI Server | Gunicorn |
| Charts | Chart.js 4 + D3.js v7 |
| Fonts | Google Fonts (Syne, DM Sans) |
