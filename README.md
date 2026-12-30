
# SentimentIQ - NLP Intelligence Platform

A professional sentiment analysis web application
developed using Python, Flask and TextBlob.

Developed for the QSkill Python Development Internship.

## Features

- Positive, negative and neutral sentiment classification
- Polarity and subjectivity analysis
- Sentiment intensity classification
- Word and character count
- Interactive analytics dashboard
- Bulk CSV sentiment analysis
- SQLite persistent analysis history
- Search and sentiment filters
- Downloadable CSV reports
- REST API endpoints
- Responsive dark-mode interface
- Automated backend tests

## Technology Stack

- Python
- Flask
- TextBlob
- Pandas
- SQLite
- HTML5
- CSS3
- JavaScript
- Chart.js
- Lucide Icons
- Pytest

## Installation

    python -m venv venv

Activate the virtual environment and install dependencies.

    pip install -r requirements.txt

## Run Application

    python app.py

Open:

http://127.0.0.1:5000

## Automated Testing

    python -m pytest tests -v

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | System health |
| POST | /api/analyze | Analyze text |
| POST | /api/bulk | Analyze CSV |
| GET | /api/history | Analysis history |
| GET | /api/statistics | Dashboard statistics |
| GET | /api/export | Download CSV |
| DELETE | /api/history | Clear history |

## Example API Request

POST /api/analyze

    {
        "text": "I love this wonderful product."
    }

## Bulk CSV Format

    text
    I love this product
    This is terrible
    The meeting starts at 10 AM

## Sentiment Classification

- Positive: polarity greater than zero
- Negative: polarity less than zero
- Neutral: polarity equal to zero

Polarity ranges from -1 to +1.

Subjectivity ranges from 0 to 1.

## Database

SQLite automatically stores analysis records locally.

## Limitations

TextBlob primarily supports English sentiment analysis.
Sarcasm and complex context may produce incorrect results.

This application is designed for local educational use.
Authentication and production deployment security are
not included.

Chart.js and Lucide icons require internet connectivity.

## Developer

Kankala Pranay Chandra

GitHub: https://github.com/pranaychandra06

## Internship

QSkill Python Development Internship

December 2026 - January 2027
