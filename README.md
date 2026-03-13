# OvaPredict - Ovarian Cancer Risk Assessment Tool

A modern, full-stack application leveraging Machine Learning to predict ovarian cancer risk based on patient metrics.

## Features
- **Machine Learning Backend**: Python Flask API using Scikit-Learn (RandomForestClassifier).
- **Stunning UI**: Modern glassmorphism design, dark mode, smooth gradient text, and micro-animations.
- **Dynamic Assessment**: Real-time rendering of risk score directly in the UI without reloading.

## Setup Instructions

### 1. Start the Backend API (Machine Learning Model)
You will need Python installed.
1. Open a terminal and navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. (Optional but recommended) Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On MacOS/Linux:
   source venv/bin/activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the Flask application. This will auto-generate the synthetic training data, train the ML model (`model.pkl`), and start the server:
   ```bash
   python app.py
   ```
   *The server should now be running on `http://localhost:5000`.*

### 2. Start the Frontend Application
1. Open a new terminal and navigate to the `frontend` folder:
   ```bash
   cd frontend
   ```
2. You can serve the files using any simple HTTP server, for example:
   ```bash
   npx serve .
   ```
   Or using Python:
   ```bash
   python -m http.server 8000
   ```
3. Open the provided local URL (e.g., `http://localhost:8000`) in your web browser.

## Medical Disclaimer
This application uses a *mock* machine learning model trained on *synthetic* data for demonstration purposes only. It is not intended for actual medical diagnosis. Consult a professional healthcare provider for medical advice.
