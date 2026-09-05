
from datetime import datetime
from database import db 

# pyrefly: ignore [missing-import]
from flask import current_app, has_app_context, request, has_request_context

class URL(db.Model):
    __tablename__ = 'urls'

    id = db.Column(db.Integer, primary_key=True)

    original_url = db.Column(db.String(2048), unique=True, nullable=False)

    short_code = db.Column(db.String(20), unique=True, nullable=False, index=True)

    click_count = db.Column(db.Integer, default=0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    last_accessed = db.Column(db.DateTime, nullable=True)

    created_by_ip = db.Column(db.String(50), nullable=True)


    def __repr__(self):
        return f'<URL {self.short_code} -> {self.original_url[:50]}>'

    def to_dict(self):
        base_url = 'http://localhost:5000'
        if has_request_context():
            base_url = request.host_url
        elif has_app_context():
            base_url = current_app.config.get('BASE_URL', 'http://localhost:5000')
        base_url = base_url.rstrip('/')

        return {
            'id': self.id,
            'original_url': self.original_url,
            'short_code': self.short_code,
            'short_url': f"{base_url}/{self.short_code}",
            'click_count': self.click_count,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'last_accessed': self.last_accessed.strftime('%Y-%m-%d %H:%M:%S') if self.last_accessed else None
        }

    def increment_clicks(self):
        self.click_count += 1
        self.last_accessed = datetime.now()
        db.session.commit()