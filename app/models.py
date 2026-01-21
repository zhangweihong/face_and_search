from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Image(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(500), nullable=False)
    upload_time = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'filepath': self.filepath,
            'url': f"/{self.filepath}"
        }

def init_db(app):
    with app.app_context():
        db.create_all()

def insert_image(filename, filepath):
    image = Image(filename=filename, filepath=filepath)
    db.session.add(image)
    db.session.commit()
    return image.id

def get_image_by_id(image_id):
    return Image.query.get(image_id)

def get_images_by_ids(id_list):
    if not id_list:
        return []
    return Image.query.filter(Image.id.in_(id_list)).all()
