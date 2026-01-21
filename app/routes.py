from flask import Blueprint, request, jsonify, current_app
import os
import uuid
from app.models import init_db, insert_image, get_images_by_ids
from app.services.face_service import (
    init_qdrant_collection,
    extract_face_embedding,
    extract_main_embedding,
    upload_face_embeddings,
    search_face
)

bp = Blueprint('api', __name__, url_prefix='')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@bp.route('/upload_batch', methods=['POST'])
def upload_batch():
    if 'images' not in request.files:
        return jsonify({'error': 'No images provided'}), 400
    
    files = request.files.getlist('images')
    uploaded_count = 0
    face_count = 0
    
    for file in files:
        if file.filename == '' or not allowed_file(file.filename):
            continue
        
        filename = f"{uuid.uuid4().hex}_{file.filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        image_id = insert_image(filename, filepath)
        
        embeddings = extract_face_embedding(filepath)
        if embeddings:
            upload_face_embeddings(image_id, embeddings)
            face_count += len(embeddings)
        
        uploaded_count += 1
    
    return jsonify({
        'message': 'Upload completed',
        'uploaded_images': uploaded_count,
        'stored_faces': face_count
    }), 200

@bp.route('/search_face', methods=['POST'])
def search_face_route():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'No image selected or invalid file type'}), 400
    
    filename = f"{uuid.uuid4().hex}_{file.filename}"
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    embedding = extract_main_embedding(filepath)
    if embedding is None:
        return jsonify({'error': 'No face detected in the image'}), 400
    
    matched_image_ids = search_face(embedding)
    
    if not matched_image_ids:
        return jsonify({
            'message': 'No matching faces found',
            'results': []
        }), 200
    
    images = get_images_by_ids(matched_image_ids)
    
    results = [img.to_dict() for img in images]
    
    return jsonify({
        'message': 'Search completed',
        'results': results
    }), 200

@bp.route('/config', methods=['GET'])
def get_config():
    return jsonify({
        'database': {
            'driver': current_app.config['DATABASE_DRIVER']
        },
        'qdrant_url': current_app.config['QDRANT_URL'],
        'qdrant_collection': current_app.config['QDRANT_COLLECTION'],
        'confidence_threshold': current_app.config['FACE_CONFIDENCE_THRESHOLD'],
        'search_threshold': current_app.config['FACE_SEARCH_THRESHOLD'],
        'vector_size': current_app.config['FACE_VECTOR_SIZE']
    }), 200

@bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok'}), 200
