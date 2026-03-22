import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
bcrypt = Bcrypt()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Print securely masked key for debugging
    hf_key = app.config.get('HUGGINGFACE_API_KEY')
    if hf_key:
        print(f"Flask loaded HF key: {hf_key[:5]}...{hf_key[-5:]}")
    else:
        print("Flask failed to load HF key")

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    # Initialize directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register user loader
    from models.user_model import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints (to be imported later when ready)
    from routes.auth_routes import auth_bp
    from routes.image_routes import image_bp
    from routes.admin_routes import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(image_bp)
    app.register_blueprint(admin_bp)

    @app.route('/health')
    def health_check():
        return {"status": "ok"}, 200

    return app
