import os
import numpy as np
import cv2
from flask import Flask, render_template, request, jsonify
from tensorflow.keras.models import load_model
from werkzeug.utils import secure_filename
import json

# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Load the trained model
MODEL_PATH = 'MedicinalPlant.h5'
try:
    model = load_model(MODEL_PATH)
    print(f"Model loaded successfully from {MODEL_PATH}")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

# Load plant information
with open('plant_info.json', 'r') as f:
    plant_database = json.load(f)

# Class labels (30 medicinal plants)
class_dict = [
    "Rasna",
    "Arive-Dantu",
    "Jackfruit",
    "Neem",
    "Basale",
    "Indian Mustard",
    "Karanda",
    "Lemon",
    "Roxburgh fig",
    "Peepal Tree",
    "Hibiscus",
    "Jasmine",
    "Mango",
    "Mint",
    "Drumstick",
    "Jamaica Cherry-Gasagase",
    "Curry",
    "Oleander",
    "Parijata",
    "Tulsi",
    "Betel",
    "Mexican Mint",
    "Indian Beech",
    "Guava",
    "Pomegranate",
    "Sandalwood",
    "Jamun",
    "Rose Apple",
    "Crape Jasmine",
    "Fenugreek"
]

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(image_path):
    """Preprocess image for model prediction"""
    try:
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        # Resize to 256x256
        img_resized = cv2.resize(img, (256, 256))
        
        # Normalize pixel values
        img_normalized = img_resized / 255.0
        
        # Add batch dimension
        img_batch = np.expand_dims(img_normalized, axis=0)
        
        return img_batch
    except Exception as e:
        print(f"Error preprocessing image: {e}")
        return None

@app.route('/')
def index():
    """Home page with upload form"""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """Handle image upload and prediction"""
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check if file is allowed
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, gif, bmp'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Preprocess image
        img_batch = preprocess_image(filepath)
        if img_batch is None:
            return jsonify({'error': 'Error processing image'}), 400
        
        # Make prediction
        prediction = model.predict(img_batch)
        pred_class_idx = np.argmax(prediction[0])
        confidence = float(prediction[0][pred_class_idx])
        
        # Get plant name and info
        plant_name = class_dict[pred_class_idx]
        plant_info = plant_database.get(plant_name, {})
        
        # Prepare response
        response = {
            'plant_name': plant_name,
            'confidence': f"{confidence * 100:.2f}%",
            'image_url': f"/{filepath}",
            'medicinal_uses': plant_info.get('medicinal_uses', 'Information not available'),
            'properties': plant_info.get('properties', 'Information not available'),
            'benefits': plant_info.get('benefits', 'Information not available')
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        print(f"Error in predict: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/result')
def result():
    """Result page"""
    return render_template('result.html')

@app.route('/live-scan')
def live_scan():
    """Live leaf scanning page"""
    return render_template('live_scan.html')

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """Handle real-time image prediction from live camera"""
    try:
        # Get base64 image data from request
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400
        
        import base64
        from io import BytesIO
        
        # Decode base64 image
        image_data = data['image'].split(',')[1]
        image_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({'error': 'Invalid image data'}), 400
        
        # Resize to 256x256
        img_resized = cv2.resize(img, (256, 256))
        img_normalized = img_resized / 255.0
        img_batch = np.expand_dims(img_normalized, axis=0)
        
        # Make prediction
        prediction = model.predict(img_batch)
        pred_class_idx = np.argmax(prediction[0])
        confidence = float(prediction[0][pred_class_idx])
        
        # Get plant name and info
        plant_name = class_dict[pred_class_idx]
        plant_info = plant_database.get(plant_name, {})
        
        # Prepare response
        response = {
            'plant_name': plant_name,
            'confidence': f"{confidence * 100:.2f}%",
            'confidence_value': confidence * 100,
            'medicinal_uses': plant_info.get('medicinal_uses', 'Information not available'),
            'properties': plant_info.get('properties', 'Information not available'),
            'benefits': plant_info.get('benefits', 'Information not available')
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        print(f"Error in api_predict: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
