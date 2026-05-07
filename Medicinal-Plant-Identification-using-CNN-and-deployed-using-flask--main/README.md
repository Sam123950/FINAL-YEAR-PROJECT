# 🌿 Medicinal Plant Identification Web Application

A Flask-based web application that identifies medicinal plants from leaf images using a trained CNN model and provides detailed information about their medicinal properties.

## 📋 Features

✅ **Image Upload & Recognition** - Upload leaf images and get instant plant identification  
✅ **AI-Powered Identification** - Uses a pre-trained CNN model trained on 30 medicinal plant species  
✅ **Confidence Scores** - See how confident the model is about each prediction  
✅ **Plant Information** - Get detailed medicinal uses, properties, and benefits  
✅ **Responsive Design** - Beautiful, mobile-friendly user interface  
✅ **Real-time Processing** - Fast image processing and predictions  

## 🎯 Supported Plants (30 Species)

Rasna, Arive-Dantu, Jackfruit, Neem, Basale, Indian Mustard, Karanda, Lemon, Roxburgh fig, Peepal Tree, Hibiscus, Jasmine, Mango, Mint, Drumstick, Jamaica Cherry, Curry, Oleander, Parijata, Tulsi, Betel, Mexican Mint, Indian Beech, Guava, Pomegranate, Sandalwood, Jamun, Rose Apple, Crape Jasmine, Fenugreek

## 📁 Project Structure

```
medicinal-plant-app/
├── app.py                          # Main Flask application
├── MedicinalPlant.h5               # Pre-trained CNN model
├── plant_info.json                 # Plant information database
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── templates/
│   ├── index.html                  # Main upload page
│   └── result.html                 # Results display page (included in index)
├── static/
│   ├── css/
│   │   └── style.css               # Custom styling
│   ├── js/
│   │   └── script.js               # Frontend logic
│   └── uploads/                    # Temporary image uploads
└── .venv/                          # Virtual environment
```

## 🛠️ Installation & Setup

### 1. **Install Dependencies**

```bash
pip install -r requirements.txt
```

### 2. **Run the Application**

```bash
python app.py
```

The application will start on `http://127.0.0.1:5000`

### 3. **Open in Browser**

Navigate to: **http://localhost:5000**

## 🚀 Usage

1. **Upload Image** - Click "Select Image File" and choose a medicinal leaf image
2. **View Preview** - See the uploaded image preview
3. **Click Identify** - Press the "Identify Plant 🌱" button
4. **View Results** - Get:
   - Plant name
   - Confidence score (%)
   - Medicinal uses
   - Plant properties
   - Health benefits

## 💻 System Requirements

- Python 3.8 or higher
- 4GB RAM minimum
- 2GB disk space (for dependencies)

## 📦 Dependencies

- **Flask 2.3.3** - Web framework
- **TensorFlow 2.14.0** - Deep learning framework
- **OpenCV 4.8.1** - Image processing
- **NumPy 1.24.3** - Numerical computing
- **Pillow 10.0.0** - Image library
- **Werkzeug 2.3.7** - WSGI utility library

## 🎨 Features Overview

### Upload Interface
- Drag-and-drop or click to select images
- Live image preview
- Support for: PNG, JPG, JPEG, GIF, BMP
- Max file size: 16MB

### Results Display
- High-resolution image display
- Confidence score with visual progress bar
- Color-coded confidence (Green: High, Yellow: Medium, Red: Low)
- Detailed medicinal information

### Responsive Design
- Works on desktop, tablet, and mobile
- Bootstrap 5 framework
- Custom CSS animations
- Smooth scrolling and transitions

## 🔧 Customization

### Add New Plants
1. Edit `plant_info.json` to add plant details
2. Retrain the model with new plant data
3. Update `class_dict` in `app.py` with new plant names

### Modify Styling
- Edit `static/css/style.css` for custom styles
- Update colors, fonts, and layouts as needed

### Change Port
In `app.py`, modify the last line:
```python
app.run(debug=True, host='127.0.0.1', port=5000)  # Change 5000 to desired port
```

## 🧠 Model Information

- **Architecture**: Convolutional Neural Network (CNN)
- **Input Size**: 256×256×3 (RGB images)
- **Training Data**: Segmented medicinal leaf images
- **Classes**: 30 medicinal plant species
- **Framework**: TensorFlow/Keras
- **Activation**: ReLU (hidden), Softmax (output)
- **Loss Function**: Categorical Crossentropy

## 📊 Performance Metrics

The model was trained on a dataset of medicinal leaf images with:
- 70% training data
- 20% validation data
- 10% test data
- 20 epochs of training
- Adam optimizer

## ⚠️ Important Notes

1. **Image Quality**: Use clear, well-lit images of plant leaves for best results
2. **Leaf Position**: Ensure the leaf is the main focus of the image
3. **Accuracy**: Confidence scores above 80% are highly reliable
4. **Plant Safety**: Always consult medical professionals before using plants medicinally
5. **Model Updates**: The model is static; retraining required for improvements

## 🐛 Troubleshooting

### Application Won't Start
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 5000 is available
- Verify Python version is 3.8+

### Model Loading Error
- Ensure `MedicinalPlant.h5` is in the same directory as `app.py`
- Check file size and integrity

### Image Upload Issues
- Verify image format is supported (PNG, JPG, JPEG, GIF, BMP)
- Check file size is under 16MB
- Ensure image is readable

### Low Accuracy Predictions
- Use clear, well-lit leaf images
- Ensure entire leaf is visible
- Try images with minimal background
- Check image resolution (at least 256×256)

## 📝 License

This project is for educational and demonstration purposes.

## 🤝 Contributing

Feel free to fork and improve this project!

## 📧 Support

For issues or questions, please refer to the model training notebook: `Model.ipynb`

---

**Created:** February 2026  
**Version:** 1.0.0  
**Status:** Demo Application
