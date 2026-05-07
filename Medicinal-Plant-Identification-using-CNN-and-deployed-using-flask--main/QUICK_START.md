# 🌿 Medicinal Plant Identification - Quick Start Guide

## Easiest Way to Run the Project

### **Option 1: Double-Click to Start (Windows)**

Simply double-click the **`START_HERE.bat`** file in the project folder. 

This will:
✅ Activate the virtual environment  
✅ Start the Flask server  
✅ Display the server address  

Then open your browser and go to: **`http://127.0.0.1:5000`**

---

### **Option 2: Manual Command Line**

**For Windows (PowerShell or Command Prompt):**
```bash
cd "C:\Users\sam\Downloads\Medicinal-Plant-Identification-using-CNN-and-deployed-using-flask--main\Medicinal-Plant-Identification-using-CNN-and-deployed-using-flask--main"

# Activate virtual environment
.\.venv\Scripts\activate.bat

# Start the app
python app.py
```

Then open: **http://127.0.0.1:5000**

---

### **Option 3: Use run.bat**

Double-click **`run.bat`** or run it from command prompt:
```bash
run.bat
```

---

## First Time Setup (If Needed)

If the virtual environment doesn't exist yet:

```bash
# Create virtual environment
python -m venv .venv

# Activate it
.\.venv\Scripts\activate.bat

# Install dependencies
.\.venv\Scripts\pip.exe install -r requirements.txt
```

Then use **`START_HERE.bat`** to run.

---

## Available Features

### 🏠 Main Page (Home)
- **URL:** http://127.0.0.1:5000
- Upload images to identify medicinal plants
- View confidence scores and plant information

### 📷 Live Scanning
- **URL:** http://127.0.0.1:5000/live-scan
- Real-time camera-based plant identification
- Instant results with confidence scores

---

## Camera Permissions (Live Scanning)

When you first access the Live Scan page, your browser will ask for camera permission.

**Allow camera access** for the live scanning feature to work.

---

## Troubleshooting

### Camera Not Working
- Allow camera permission in browser settings
- Close other apps using the camera
- Refresh the page (F5)

### Virtual Environment Errors
- Delete the `.venv` folder
- Run: `python -m venv .venv`
- Run: `.\.venv\Scripts\pip.exe install -r requirements.txt`

### Port Already in Use
If port 5000 is already in use, edit `app.py` and change the port number in the last line:
```python
app.run(debug=True, host='127.0.0.1', port=5001)  # Change 5000 to 5001
```

---

## Stop the Server

Press **CTRL+C** in the command window to stop the Flask server.

---

**Enjoy using the Medicinal Plant Identification System! 🌱**
