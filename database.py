

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    db.init_app(app)  # Register this Flask app with the SQLAlchemy instance
    with app.app_context():
        from models import URL

        db.create_all()

    print("✅ Database initialized successfully!")
    print(f"Database location: {app.config['SQLALCHEMY_DATABASE_URI']}")

