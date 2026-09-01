# URL Shortener & Analytics Microservice

A production-grade, full-stack URL shortening service engineered with **Python**, **Flask**, and **SQLAlchemy**. Built with a focus on clean software architecture, RESTful API design, database abstraction, and seamless cloud deployment.

---

## 🎯 Why I Built This

URL shorteners are deceptively complex systems. Behind a simple link redirect lies the need for low latency, collision-resistant code generation, real-time analytics, and database concurrency under load. 

I built this project to demonstrate end-to-end full-stack engineering skills—from architectural choices like the **Application Factory Pattern** and **ORM abstractions** to production optimizations with **Gunicorn** and **PostgreSQL**.

---

## ✨ Key Features & Capabilities

* **⚡ Fast & Collision-Resistant Shortening**: Generates 6-character unique codes using hash/random generation with automatic database collision retries.
* **📈 Click Analytics & Tracking**: Tracks total link clicks, creation dates, last-accessed timestamps, and client IP addresses.
* **🔌 RESTful API Suite**: Clean endpoints for shortening, retrieving statistics, paginating link history, and deleting records.
* **💻 Interactive Frontend**: Modern, responsive UI featuring instant URL copying, interactive statistics, and status feedback.
* **🛡️ Defensive Validation**: Comprehensive URL schema verification (`http://`, `https://`), domain checks, and payload bounds.
* **🌐 Production-Ready Architecture**: Configured with environment-driven settings, WSGI entrypoints, and multi-database support (SQLite for local dev, PostgreSQL for production).

---

## 🧠 Architectural & Engineering Decisions

| Choice | Implementation | Engineering Rationale |
| :--- | :--- | :--- |
| **App Architecture** | Flask Application Factory (`create_app`) | Decouples app instantiation, avoids circular imports, and allows switching configurations easily between Dev, Testing, and Production. |
| **Database ORM** | SQLAlchemy | Provides object-relational mapping, transactional safety (`commit`/`rollback`), and allows seamless database switching. |
| **Production DB** | PostgreSQL (over SQLite) | SQLite locks the whole database file during write ops (e.g., updating click counts). PostgreSQL provides multi-user concurrency and ACID reliability under high traffic. |
| **WSGI Server** | Gunicorn | Flask’s built-in server is single-threaded and unsafe for production. Gunicorn manages multiple worker processes for high availability. |

---

## 🛠️ Tech Stack

* **Backend**: Python 3.x, Flask 2.3, Flask-SQLAlchemy
* **Frontend**: HTML5, Jinja2 Templates, Custom Vanilla CSS3 (Glassmorphism UI)
* **Production Server**: Gunicorn WSGI
* **Databases**: SQLite (Development) / PostgreSQL (Production)
* **Configuration**: Python-Dotenv, Environment Variables

---

## 🚀 Quick Start (Local Setup)

Get the application up and running locally in under 2 minutes:

```bash
# 1. Clone repository
git clone https://github.com/your-username/python-url-shortener.git
cd python-url-shortener

# 2. Set up virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run application
python app.py
```

Visit `http://localhost:5000` in your web browser.

---

## 🔌 API Endpoints Summary

| Method | Endpoint | Description | Sample Payload / Params |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/shorten` | Shorten a long URL | `{"url": "https://example.com/long-page"}` |
| `GET` | `/<short_code>` | Redirect to original long URL | Redirects with `302 Found` |
| `GET` | `/api/stats/<short_code>` | Fetch click statistics & metadata | None |
| `GET` | `/api/urls` | Get all shortened URLs (Paginated) | `?page=1&per_page=10` |
| `DELETE` | `/api/urls/<short_code>` | Delete a shortened link | None |

### Sample Response (`POST /api/shorten`)
```json
{
  "success": true,
  "message": "Short URL created successfully",
  "data": {
    "id": 1,
    "original_url": "https://example.com/very/long/path",
    "short_code": "aB3xY9",
    "short_url": "http://localhost:5000/aB3xY9",
    "click_count": 0,
    "created_at": "2026-09-02 02:45:00",
    "last_accessed": null
  }
}
```

---

## 🌍 Production Deployment Guide

This repository includes a [`Procfile`](Procfile) and [`wsgi.py`](wsgi.py) ready for deployment on platforms like **Render**, **Railway**, or **AWS/VPS**.

1. **Set Environment Variables**:
   * `FLASK_ENV` = `production`
   * `SECRET_KEY` = `your-secure-random-secret-key`
   * `DATABASE_URL` = `postgresql://user:password@hostname:5432/dbname`
   * `BASE_URL` = `https://your-app-domain.com`

2. **Start Command**:
   ```bash
   gunicorn wsgi:app
   ```

---

## 📂 Project Structure

```
python-url-shortener/
├── app.py              # Application Factory & API Route Handlers
├── config.py           # Environment configurations (Dev & Production)
├── database.py         # SQLAlchemy instance & DB initializers
├── models.py           # Database Model definitions (URL schema)
├── utility.py          # Helper functions (Code generation & validation)
├── wsgi.py             # WSGI entrypoint for Gunicorn production server
├── requirements.txt    # Python dependencies
├── Procfile            # Deployment process file for Cloud platforms
├── .env.example        # Example environment configuration template
├── .gitignore          # Git ignore file for security & clean commits
├── templates/          # HTML Templates (index.html, 404.html)
└── static/             # Custom CSS styling (style.css)
```

---

## 📩 Contact & Connect

If you'd like to talk about this project or potential backend/full-stack developer opportunities, feel free to connect!

* **GitHub**: [Your GitHub Profile](https://github.com)
* **LinkedIn**: [Your LinkedIn Profile](https://linkedin.com)
* **Email**: your.email@example.com
