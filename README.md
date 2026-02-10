# Document Forensics Tool

A full-stack application for analyzing documents (PDFs and Images) to detect manipulation, forgery, and AI-generated content.

## Overview

This tool provides a comprehensive suite of forensic analysis techniques:
- **Metadata Analysis**: Checks for inconsistencies in file metadata.
- **Visual Analysis**: detailed visual inspection.
- **Pixel Analysis**: Deep analysis of pixel data.
- **AI Detection**: Uses advanced AI models (Ollama/Llama 3.2, EfficientNet) to detect AI-generated content.
- **Heatmaps**: Visualizes potential tampered regions.

## Tech Stack

- **Frontend**: React, Vite, TailwindCSS
- **Backend**: FastAPI, Python, SQLAlchemy
- **AI/ML**: Ollama (Llama 3.2), PyTorch, EasyOCR, Scikit-learn
- **Database**: PostgreSQL

## Prerequisites

Ensure you have the following installed:
- [Node.js](https://nodejs.org/) (v16+)
- [Python](https://www.python.org/) (v3.10+)
- [Ollama](https://ollama.com/) (with `llama3.2` model pulled)
- [PostgreSQL](https://www.postgresql.org/)

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
# Activate virtual environment:
# Windows: .venv\Scripts\activate
# Mac/Linux: source .venv/bin/activate

pip install -r requirements.txt

# Ensure PostgreSQL is running and DATABASE_URL is set in .env
# Example .env: DATABASE_URL=postgresql://user:password@localhost/dbname

# Run the server
python main.py
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The application will be available at `http://localhost:5173`.
