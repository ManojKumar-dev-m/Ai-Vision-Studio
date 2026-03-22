from datetime import datetime
from app import db

class Image(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    prompt = db.Column(db.Text, nullable=False)
    negative_prompt = db.Column(db.Text, nullable=True)
    image_path = db.Column(db.String(255), nullable=False)
    style = db.Column(db.String(50), nullable=True)
    size = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"Image(User: '{self.user_id}', Prompt: '{self.prompt[:20]}...', Path: '{self.image_path}')"
