import os
import numpy as np
import cv2
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from tensorflow.keras.models import load_model
import json
from datetime import datetime
import uuid

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medicinal_plants.db'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    identifications = db.relationship('Identification', backref='user', lazy=True)
    favorites = db.relationship('Favorite', backref='user', lazy=True)
    reviews = db.relationship('Review', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }


class Plant(db.Model):
    """Plant model for storing plant information"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    scientific_name = db.Column(db.String(255))
    family = db.Column(db.String(255))
    description = db.Column(db.Text)
    medicinal_uses = db.Column(db.JSON)
    properties = db.Column(db.JSON)
    benefits = db.Column(db.JSON)
    side_effects = db.Column(db.Text)
    contraindications = db.Column(db.Text)
    habitat = db.Column(db.String(255))
    region = db.Column(db.String(255))
    images = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    identifications = db.relationship('Identification', backref='plant', lazy=True)
    favorites = db.relationship('Favorite', backref='plant', lazy=True)
    reviews = db.relationship('Review', backref='plant', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'scientific_name': self.scientific_name,
            'family': self.family,
            'description': self.description,
            'medicinal_uses': self.medicinal_uses,
            'properties': self.properties,
            'benefits': self.benefits,
            'side_effects': self.side_effects,
            'contraindications': self.contraindications,
            'habitat': self.habitat,
            'region': self.region,
            'images': self.images,
            'created_at': self.created_at.isoformat()
        }


class Identification(db.Model):
    """Model to track plant identifications"""
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    plant_id = db.Column(db.Integer, db.ForeignKey('plant.id'), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user_feedback = db.Column(db.String(10))  # correct, incorrect, unsure
    
    def to_dict(self):
        return {
            'id': self.id,
            'plant': self.plant.to_dict() if self.plant else None,
            'confidence': self.confidence,
            'image_url': self.image_url,
            'timestamp': self.timestamp.isoformat(),
            'user_feedback': self.user_feedback
        }


class Favorite(db.Model):
    """Model for user favorites"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plant_id = db.Column(db.Integer, db.ForeignKey('plant.id'), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    __table_args__ = (db.UniqueConstraint('user_id', 'plant_id', name='unique_favorite'),)
    
    def to_dict(self):
        return {
            'id': self.id,
            'plant': self.plant.to_dict() if self.plant else None,
            'added_at': self.added_at.isoformat(),
            'notes': self.notes
        }


class Review(db.Model):
    """Model for plant reviews and ratings"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plant_id = db.Column(db.Integer, db.ForeignKey('plant.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user': self.user.to_dict() if self.user else None,
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.isoformat()
        }


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Load the trained model
MODEL_PATH = 'MedicinalPlant.h5'
try:
    model = load_model(MODEL_PATH)
    print(f"✓ Model loaded successfully from {MODEL_PATH}")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    model = None

# Load plant information
with open('plant_info.json', 'r') as f:
    plant_database = json.load(f)

# Class labels (30 medicinal plants)
class_dict = [
    "Rasna", "Arive-Dantu", "Jackfruit", "Neem", "Basale",
    "Indian Mustard", "Karanda", "Lemon", "Roxburgh fig", "Peepal Tree",
    "Hibiscus", "Jasmine", "Mango", "Mint", "Drumstick",
    "Jamaica Cherry-Gasagase", "Curry", "Oleander", "Parijata", "Tulsi",
    "Betel", "Mexican Mint", "Indian Beech", "Guava", "Pomegranate",
    "Sandalwood", "Jamun", "Rose Apple", "Crape Jasmine", "Fenugreek"
]

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_image(image_path):
    """Preprocess image for model prediction"""
    try:
        img = cv2.imread(image_path)
        if img is None:
            return None
        img_resized = cv2.resize(img, (256, 256))
        img_normalized = img_resized / 255.0
        img_batch = np.expand_dims(img_normalized, axis=0)
        return img_batch
    except Exception as e:
        print(f"Error preprocessing image: {e}")
        return None

# Routes

@app.route('/')
def index():
    """Home page"""
    stats = {
        'total_plants': len(class_dict),
        'total_identifications': Identification.query.count(),
        'total_users': User.query.count()
    }
    return render_template('index.html', stats=stats)

@app.route('/auth/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        data = request.get_json()
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        user = User(username=data['username'], email=data['email'])
        user.set_password(data['password'])
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        return jsonify({'message': 'Registration successful', 'redirect': url_for('dashboard')}), 201
    
    return render_template('auth/register.html')

@app.route('/auth/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        data = request.get_json()
        user = User.query.filter_by(username=data['username']).first()
        
        if user and user.check_password(data['password']):
            login_user(user)
            return jsonify({'message': 'Login successful', 'redirect': url_for('dashboard')}), 200
        
        return jsonify({'error': 'Invalid credentials'}), 401
    
    return render_template('auth/login.html')

@app.route('/auth/logout')
@login_required
def logout():
    """User logout"""
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    identifications = Identification.query.filter_by(user_id=current_user.id).order_by(Identification.timestamp.desc()).limit(10).all()
    favorites = Favorite.query.filter_by(user_id=current_user.id).all()
    stats = {
        'total_identifications': Identification.query.filter_by(user_id=current_user.id).count(),
        'total_favorites': len(favorites),
        'accuracy_rate': 'N/A'  # Calculate based on user feedback
    }
    return render_template('dashboard.html', identifications=identifications, favorites=favorites, stats=stats)

@app.route('/plants')
def plants_gallery():
    """Plants gallery/browser"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    
    if search:
        plants = Plant.query.filter(Plant.name.ilike(f'%{search}%')).paginate(page=page, per_page=12)
    else:
        plants = Plant.query.paginate(page=page, per_page=12)
    
    return render_template('plants.html', plants=plants, search=search)

@app.route('/plants/<int:plant_id>')
def plant_detail(plant_id):
    """Detailed plant page"""
    plant = Plant.query.get_or_404(plant_id)
    reviews = Review.query.filter_by(plant_id=plant_id).all()
    is_favorite = False
    
    if current_user.is_authenticated:
        is_favorite = Favorite.query.filter_by(user_id=current_user.id, plant_id=plant_id).first() is not None
    
    return render_template('plant_detail.html', plant=plant, reviews=reviews, is_favorite=is_favorite)

@app.route('/predict', methods=['POST'])
def predict():
    """Handle image upload and prediction"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        img_batch = preprocess_image(filepath)
        if img_batch is None:
            return jsonify({'error': 'Error processing image'}), 400
        
        prediction = model.predict(img_batch)
        pred_class_idx = np.argmax(prediction[0])
        confidence = float(prediction[0][pred_class_idx])
        
        plant_name = class_dict[pred_class_idx]
        plant_info = plant_database.get(plant_name, {})
        
        # Create identification record
        plant = Plant.query.filter_by(name=plant_name).first()
        if not plant:
            plant = Plant(name=plant_name)
            db.session.add(plant)
            db.session.commit()
        
        identification = Identification(
            plant_id=plant.id,
            user_id=current_user.id if current_user.is_authenticated else None,
            confidence=confidence,
            image_url=f"/{filepath}"
        )
        db.session.add(identification)
        db.session.commit()
        
        response = {
            'plant_name': plant_name,
            'confidence': f"{confidence * 100:.2f}%",
            'image_url': f"/{filepath}",
            'medicinal_uses': plant_info.get('medicinal_uses', 'Information not available'),
            'properties': plant_info.get('properties', 'Information not available'),
            'benefits': plant_info.get('benefits', 'Information not available'),
            'identification_id': identification.id
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        print(f"Error in predict: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/favorites', methods=['POST'])
@login_required
def add_favorite():
    """Add plant to favorites"""
    data = request.get_json()
    plant_id = data.get('plant_id')
    
    if not Plant.query.get(plant_id):
        return jsonify({'error': 'Plant not found'}), 404
    
    favorite = Favorite(user_id=current_user.id, plant_id=plant_id)
    db.session.add(favorite)
    db.session.commit()
    
    return jsonify({'message': 'Added to favorites'}), 201

@app.route('/api/favorites/<int:plant_id>', methods=['DELETE'])
@login_required
def remove_favorite(plant_id):
    """Remove plant from favorites"""
    favorite = Favorite.query.filter_by(user_id=current_user.id, plant_id=plant_id).first_or_404()
    db.session.delete(favorite)
    db.session.commit()
    
    return jsonify({'message': 'Removed from favorites'}), 200

@app.route('/api/reviews', methods=['POST'])
@login_required
def add_review():
    """Add review for a plant"""
    data = request.get_json()
    plant_id = data.get('plant_id')
    
    if not Plant.query.get(plant_id):
        return jsonify({'error': 'Plant not found'}), 404
    
    review = Review(
        user_id=current_user.id,
        plant_id=plant_id,
        rating=data.get('rating'),
        comment=data.get('comment')
    )
    db.session.add(review)
    db.session.commit()
    
    return jsonify({'message': 'Review added'}), 201

@app.route('/api/search')
def search_plants():
    """Search plants by various criteria"""
    query = request.args.get('q', '', type=str)
    filter_type = request.args.get('filter', 'name', type=str)
    
    if filter_type == 'uses':
        plants = Plant.query.filter(Plant.medicinal_uses.ilike(f'%{query}%')).all()
    elif filter_type == 'benefits':
        plants = Plant.query.filter(Plant.benefits.ilike(f'%{query}%')).all()
    else:  # name
        plants = Plant.query.filter(Plant.name.ilike(f'%{query}%')).all()
    
    return jsonify([plant.to_dict() for plant in plants]), 200

@app.route('/api/stats')
def get_stats():
    """Get application statistics"""
    stats = {
        'total_plants': Plant.query.count(),
        'total_identifications': Identification.query.count(),
        'total_users': User.query.count(),
        'total_reviews': Review.query.count(),
        'most_identified': get_most_identified_plants(5),
        'accuracy_stats': get_accuracy_stats()
    }
    return jsonify(stats), 200

def get_most_identified_plants(limit=5):
    """Get most identified plants"""
    from sqlalchemy import func
    results = db.session.query(Plant.name, func.count(Identification.id).label('count')) \
        .join(Identification) \
        .group_by(Plant.id) \
        .order_by(func.count(Identification.id).desc()) \
        .limit(limit) \
        .all()
    return [{'name': name, 'count': count} for name, count in results]

def get_accuracy_stats():
    """Calculate accuracy from user feedback"""
    correct = Identification.query.filter_by(user_feedback='correct').count()
    incorrect = Identification.query.filter_by(user_feedback='incorrect').count()
    total = correct + incorrect
    
    if total == 0:
        return {'accuracy': 0, 'total_feedback': 0}
    
    return {'accuracy': (correct / total) * 100, 'total_feedback': total}

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='127.0.0.1', port=5000)
