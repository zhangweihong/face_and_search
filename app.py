from flask import Flask, request, jsonify
import os
import uuid
from models import init_db, insert_image, get_image_ids_by_ids
from face_service import init_qdrant_collection, extract_face_embedding, extract_main_embedding, upload_face_embeddings, search_face

app = Flask(__name__)
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/upload_batch', methods=['POST'])
def upload_batch():
    if 'images' not in request.files:
        return jsonify({'error': 'No images provided'}), 400
    
    files = request.files.getlist('images')
    uploaded_count = 0
    face_count = 0
    
    for file in files:
        if file.filename == '':
            continue
        
        filename = f"{uuid.uuid4().hex}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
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

@app.route('/search_face', methods=['POST'])
def search_face_route():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400
    
    filename = f"{uuid.uuid4().hex}_{file.filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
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
    
    images = get_image_ids_by_ids(matched_image_ids)
    
    results = []
    for img in images:
        results.append({
            'id': img['id'],
            'url': f"/{img['filepath']}"
        })
    
    return jsonify({
        'message': 'Search completed',
        'results': results
    }), 200

if __name__ == '__main__':
    init_db()
    init_qdrant_collection()
    print("System initialized successfully!")
    print("Qdrant collection 'face_collection' is ready!")
    app.run(host='0.0.0.0', port=5001, debug=True)
