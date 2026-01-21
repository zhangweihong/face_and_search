import os
import cv2
import face_recognition
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from flask import current_app
import uuid

client = None

def get_client():
    global client
    if client is None:
        client = QdrantClient(url=current_app.config['QDRANT_URL'])
    return client

def init_qdrant_collection():
    qdrant_client = get_client()
    collection_name = current_app.config['QDRANT_COLLECTION']
    collections = qdrant_client.get_collections()
    collection_names = [col.name for col in collections.collections]
    
    if collection_name not in collection_names:
        qdrant_client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=current_app.config['FACE_VECTOR_SIZE'],
                distance=Distance.COSINE
            )
        )

def extract_face_embedding(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return []
    
    rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_img)
    
    if not face_locations:
        return []
    
    face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
    confidence_threshold = current_app.config['FACE_CONFIDENCE_THRESHOLD']
    
    valid_embeddings = []
    for encoding in face_encodings:
        valid_embeddings.append({
            'embedding': encoding,
            'confidence': 1.0
        })
    
    return valid_embeddings

def extract_main_embedding(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None
    
    rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_img)
    
    if not face_locations:
        return None
    
    face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
    return face_encodings[0]

def upload_face_embeddings(image_id, embeddings):
    if not embeddings:
        return
    
    qdrant_client = get_client()
    collection_name = current_app.config['QDRANT_COLLECTION']
    
    points = []
    for emb in embeddings:
        point_id = str(uuid.uuid4())
        points.append(PointStruct(
            id=point_id,
            vector=emb['embedding'].tolist(),
            payload={
                'image_id': image_id,
                'confidence': float(emb['confidence'])
            }
        ))
    
    qdrant_client.upsert(
        collection_name=collection_name,
        points=points
    )

def search_face(embedding, limit=10):
    qdrant_client = get_client()
    collection_name = current_app.config['QDRANT_COLLECTION']
    search_threshold = current_app.config['FACE_SEARCH_THRESHOLD']
    
    results = qdrant_client.query_points(
        collection_name=collection_name,
        query=embedding.tolist(),
        limit=limit,
        score_threshold=search_threshold
    )
    
    matched_image_ids = []
    for hit in results.points:
        image_id = hit.payload.get('image_id')
        if image_id and image_id not in matched_image_ids:
            matched_image_ids.append(image_id)
    
    return matched_image_ids
