import os
from flask import Flask, render_template
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config
from models import db, User, Thread, Screenshot, Guide
from auth import auth_bp
from main import main_bp
from screenshots import screenshots_bp
from guides import guides_bp
from admin import admin_bp

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__,
            static_folder=os.path.join(BASE_DIR, 'static'),
            template_folder=os.path.join(BASE_DIR, 'templates'))
app.config.from_object(Config)

os.makedirs(os.path.join(BASE_DIR, 'instance'), exist_ok=True)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
csrf = CSRFProtect(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Пожалуйста, войдите, чтобы продолжить.'
login_manager.login_message_category = 'error'

app.register_blueprint(auth_bp)
app.register_blueprint(main_bp)
app.register_blueprint(screenshots_bp)
app.register_blueprint(guides_bp)
app.register_blueprint(admin_bp)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def index():
    stats = {
        'users': User.query.count(),
        'threads': Thread.query.count(),
        'screenshots': Screenshot.query.count(),
        'guides': Guide.query.count(),
    }
    latest_threads = Thread.query.order_by(Thread.created_at.desc()).limit(3).all()
    latest_screenshots = Screenshot.query.order_by(Screenshot.created_at.desc()).limit(4).all()
    latest_guides = Guide.query.order_by(Guide.created_at.desc()).limit(3).all()

    return render_template('index.html', stats=stats,
                           latest_threads=latest_threads,
                           latest_screenshots=latest_screenshots,
                           latest_guides=latest_guides)

if __name__ == '__main__':
    app.run(debug=True)