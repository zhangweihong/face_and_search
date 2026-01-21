from app import create_app
from app.models import init_db
from app.services.face_service import init_qdrant_collection

app = create_app('development')

if __name__ == '__main__':
    with app.app_context():
        init_db(app)
        init_qdrant_collection()
    
    print("System initialized successfully!")
    print(f"Qdrant collection '{app.config['QDRANT_COLLECTION']}' is ready!")
    print(f"Confidence threshold: {app.config['FACE_CONFIDENCE_THRESHOLD']}")
    print(f"Search threshold: {app.config['FACE_SEARCH_THRESHOLD']}")
    app.run(host='0.0.0.0', port=5001, debug=True)
