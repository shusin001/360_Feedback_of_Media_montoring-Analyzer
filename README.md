# 360 Feedback of Media Monitoring – Analyzer
AI-powered platform for multilingual news aggregation, sentiment analysis, departmental classification, and real-time alerting.

## Overview
This system collects news from multiple sources, analyzes sentiment using a transformer model (DistilBERT), assigns department categories, and displays results through a structured dashboard. It supports English, Tamil, Telugu, Malayalam, and Bengali. The project integrates Flask (backend), React + Vite (frontend), MongoDB Atlas (database), and SMTP-based alert notifications. A PDF Analyzer is also included for processing offline documents.

## Features

### 1. Multilingual News Aggregation
- English RSS feeds (Times of India, The Hindu).
- Regional language news using NewsData.io API.
- Supports Tamil, Telugu, Malayalam, and Bengali.

### 2. Sentiment Analysis
- Uses DistilBERT through Hugging Face Transformers.
- Classifies articles as Positive or Negative.
- Includes prediction confidence scores.

### 3. Department Classification
Automatically assigns articles to:
Finance, Health, Education, Environment, Defense, Agriculture, Technology, Transport.

### 4. Cloud Database (MongoDB Atlas)
- Stores processed articles, metadata, timestamps, and user profiles.
- Optimized for fast retrieval with indexing.

### 5. Real-Time Alerts
- SMTP-based email notifications for negative articles.
- Useful for crisis management and fast decision-making.

### 6. Frontend Dashboard (React + Vite)
- Categorized news cards with sentiment and department tags.
- Filter by language, sentiment, department.
- Responsive layout suitable for continuous monitoring.

### 7. PDF Analyzer
- Upload PDF reports or documents.
- Extracts text, performs sentiment analysis, assigns department tags.

## System Architecture

### Backend (Flask)
Handles:
- News ingestion (RSS + API)
- Text preprocessing
- Sentiment inference (DistilBERT)
- Keyword-based department classification
- MongoDB interactions
- REST API endpoints

### Frontend (React + Vite)
Handles:
- Visualization of categorized articles
- Filter and search controls
- PDF upload interface
- Real-time alert display

### Database (MongoDB Atlas)
- Stores multilingual news records
- Indexing improves performance on large datasets

## Project Structure

360_Feedback_of_Media_Monitoring-Analyzer
│── backend/
│ ├── app.py
│ ├── fetch_news.py
│ ├── sentiment_model.py
│ ├── classify.py
│ ├── pdf_reader.py
│ └── config.py
│
│── frontend/
│ ├── src/
│ │ ├── components/
│ │ ├── pages/
│ │ └── services/
│ └── vite.config.js
│
│── requirements.txt
│── .gitignore
│── README.md

bash
Copy code

## Installation and Setup

### Clone the Repository
```bash
git clone https://github.com/shusin001/360_Feedback_of_Media_montoring-Analyzer
cd 360_Feedback_of_Media_montoring-Analyzer
Backend Setup (Flask)
Install Dependencies
bash
Copy code
pip install -r requirements.txt
Run Backend Server
bash
Copy code
python app.py
Backend URL:
http://localhost:5000/

Frontend Setup (React + Vite)
Install Dependencies
bash
Copy code
cd frontend
npm install
Start Frontend Server
bash
Copy code
npm run dev
Frontend URL:
http://localhost:5173/

Environment Variables
Create a .env file in backend with:

ini
Copy code
MONGO_URI=your_mongodb_atlas_url
NEWSDATA_API_KEY=your_api_key
SMTP_EMAIL=your_email
SMTP_PASSWORD=your_password
SECRET_KEY=your_flask_secret
Output Screenshots
Add the following (optional):

Homepage Dashboard

Alert Notification Popup

PDF Analyzer Results

Future Enhancements
Improve multilingual sentiment accuracy using fine-tuned XLM-R or IndicBERT.

Implement multi-label classification.

Add topic modeling or trend detection.

Integrate real-time streaming via WebSockets or Kafka.

Add visual analytics dashboards.

Build mobile app or PWA version.
