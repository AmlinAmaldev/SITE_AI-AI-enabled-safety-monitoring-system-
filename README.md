# SITE AI

AI-Powered Construction Site Safety Monitoring System

## Overview

SITE AI is an AI-powered computer vision system designed to
monitor construction sites and identify potential safety risks
in real time.

## Key Features

- Worker detection
- PPE detection
- Safety violation detection
- Collision risk detection
- Real-time monitoring
- Event logging
- Risk analysis
- Backend API
- Web-based dashboard

## System Architecture

Camera/Input
      ↓
Computer Vision Model
      ↓
Object Detection
      ↓
Safety Analysis
      ↓
Risk Assessment
      ↓
Event Logger
      ↓
FastAPI Backend
      ↓
SITE AI Dashboard

## Technology Stack

- Python
- YOLO
- OpenCV
- FastAPI
- JavaScript/React
- HTML/CSS
- REST API

## Project Structure

SITE_AI/
├── backend/
├── frontend/
├── models/
├── requirements.txt
├── README.md
└── .gitignore

## How to Run

### Clone the repository

git clone <your-repository-url>

### Create virtual environment

python -m venv venv

### Activate environment

Windows:

venv\Scripts\activate

### Install dependencies

pip install -r requirements.txt

### Start backend

python -m uvicorn backend.main:app --reload

## Future Scope

- Cloud deployment
- Multi-camera monitoring
- Advanced risk prediction
- Real-time notifications
- Edge deployment
