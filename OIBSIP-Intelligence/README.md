@'
# OIBSIP Intelligence

A Machine Learning Analytics Workspace for House Price Prediction, Wine Quality Prediction, and Credit Card Fraud Detection.

## Features

- House Price Prediction
- Wine Quality Prediction
- Credit Card Fraud Detection
- Interactive Analytics Dashboard
- Dark and Light Theme Support
- Backend Health Monitoring
- REST API Integration

## Technologies

- Python
- FastAPI
- Uvicorn
- HTML5
- CSS3
- JavaScript
- Scikit-learn
- NumPy
- Pandas
- Joblib

## Project Structure

```text
OIBSIP-Intelligence/
├── backend/
│   ├── main.py
│   └── models/
│       ├── house/
│       ├── wine/
│       └── fraud/
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── requirements.txt
└── README.md





# OIBSIP Intelligence
### Machine Learning Analytics Workspace

A unified Machine Learning web application for House Price Prediction, Wine Quality Prediction, and Credit Card Fraud Detection.

---

## 1. Project Overview

OIBSIP Intelligence is a web-based Machine Learning analytics platform that integrates three prediction modules into one interactive dashboard.

The application uses a FastAPI backend and an HTML, CSS, and JavaScript frontend.

## 2. Main Features

- House Price Prediction
- Wine Quality Prediction
- Credit Card Fraud Detection
- Interactive Analytics Dashboard
- Dark and Light Theme Support
- REST API Integration
- Backend Health Monitoring
- Responsive User Interface

## 3. Technologies Used

**Backend**
- Python
- FastAPI
- Uvicorn
- Scikit-learn
- NumPy
- Pandas
- Joblib

**Frontend**
- HTML5
- CSS3
- JavaScript

## 4. Project Structure

```text
OIBSIP-Intelligence/
│
├── backend/
│   ├── main.py
│   └── models/
│       ├── house/
│       ├── wine/
│       └── fraud/
│
├── frontend/
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
│
├── requirements.txt
└── README.md
```

## 5. Installation Instructions

### Step 1: Clone the Repository

```bash
git clone https://github.com/vinay-yallabandi/OIBSIP-Internship-Projects.git
```

### Step 2: Open the Project Folder

```bash
cd OIBSIP-Internship-Projects/OIBSIP-Intelligence
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## 6. How to Run the Application

### Step 1: Start the Backend Server

Open a terminal inside the OIBSIP-Intelligence folder.

Run:

```bash
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

Health Check:

http://127.0.0.1:8000/health

### Step 2: Start the Frontend Server

Open a second terminal inside the OIBSIP-Intelligence folder.

Run:

```bash
python -m http.server 5500 --directory frontend
```

### Step 3: Open the Dashboard

Open your desktop browser and visit:

http://127.0.0.1:5500

The OIBSIP Intelligence dashboard will open in your browser.

Keep both backend and frontend terminals running while using the application.

## 7. Dashboard Instructions

1. Open the dashboard using the frontend URL.
2. Navigate through the available dashboard sections.
3. Select House Prediction to use the house price prediction module.
4. Select Wine Quality to use the wine quality prediction module.
5. Select Fraud Detection to use the fraud detection module.
6. Enter the required input values.
7. Submit the prediction request.
8. Review the prediction result displayed on the dashboard.
9. Use the theme control to switch between Dark and Light modes.

## 8. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome information |
| GET | `/health` | Backend health status |
| POST | `/predict/house` | House price prediction |
| POST | `/predict/wine` | Wine quality prediction |
| POST | `/predict/fraud` | Credit card fraud detection |

## 9. Machine Learning Models

| Module | Algorithm |
|---|---|
| House Price Prediction | Linear Regression |
| Wine Quality Prediction | Random Forest |
| Fraud Detection | Random Forest |

The trained model artifacts are loaded by the backend when the application starts.

## 10. Rules and Regulations

- Do not modify or delete existing project files unnecessarily.
- Keep the backend and frontend folder structures intact.
- Do not rename model files without updating the backend configuration.
- Install the dependencies listed in `requirements.txt`.
- Start the backend before using prediction features.
- Keep both servers running during application usage.
- Enter valid input values in the prediction forms.
- Do not expose private API keys, credentials, or sensitive information.
- Use the application for educational and demonstration purposes.
- Do not treat machine learning predictions as guaranteed real-world outcomes.

## 11. Troubleshooting

**Backend not starting**
- Check whether all dependencies are installed.
- Verify that the correct project directory is open.
- Check whether port 8000 is available.

**Dashboard not opening**
- Confirm that the frontend server is running.
- Verify the frontend URL.
- Check whether port 5500 is available.

**Prediction errors**
- Confirm that the trained model files exist.
- Ensure the backend is running.
- Check the API documentation for endpoint availability.
- Verify that the entered values are valid.

## 12. Requirements

The project requires:

- Python installed on the system.
- A modern web browser.
- Internet connection for initial dependency installation.
- All required trained model files.
- Dependencies listed in `requirements.txt`.

## 13. Author

**Yallabandi Vinay**

GitHub: https://github.com/vinay-yallabandi

## 14. Internship Information

Developed as part of the **Oasis Infobyte Internship Program (OIBSIP)**.

---

**OIBSIP Intelligence – Machine Learning Analytics Workspace**
