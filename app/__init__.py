import os
from flask import Flask
from config import config
from app.models import db

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    db.init_app(app)
    
    from app.routes import bp
    app.register_blueprint(bp)
    
    return app
