from app import create_app, db
from models.user_model import User
from models.image_model import Image
from models.credit_model import UsageLog

def init_db():
    app = create_app()
    with app.app_context():
        db.create_all()
        print("Database initialized successfully.")

        # Create admin user if it doesn't exist
        from app import bcrypt
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            hashed_password = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin = User(username='admin', email='admin@aivision.com', password_hash=hashed_password, role='admin', credits=9999)
            db.session.add(admin)
            db.session.commit()
            print("Admin user created (admin/admin123).")

if __name__ == '__main__':
    init_db()
