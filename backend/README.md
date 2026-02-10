# Document Forensics Backend

FastAPI backend for the Document Forensics Tool.

## Features

- **Multi-Stage Analysis Pipeline**:
    - Stage 1: Metadata
    - Stage 2: Visual
    - Stage 3: Pixel
    - Stage 4: AI Detection (EfficientNet + Llama 3.2)
- **OCR**: Uses EasyOCR for text extraction.
- **Database**: Stores analysis results in PostgreSQL.
- **LLM Integration**: Uses Ollama (Llama 3.2) for natural language reporting.

## Setup

1.  **Create Virtual Environment**:
    ```bash
    python -m venv .venv
    ```

2.  **Activate Virtual Environment**:
    - Windows: `.venv\Scripts\activate`
    - Mac/Linux: `source .venv/bin/activate`

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Database Configuration**:
    - Create a `.env` file in the `backend` directory.
    - Add your PostgreSQL connection string:
      ```env
      DATABASE_URL=postgresql://user:password@localhost/dbname
      ```
    - Ensure the database exists.

5.  **Ollama Setup**:
    - Install [Ollama](https://ollama.com/).
    - Pull the diverse language model:
      ```bash
      ollama pull llama3.2
      ```

## Running the Server

Start the backend server:

```bash
python main.py
```

Or using Uvicorn directly:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.
Docs available at `http://localhost:8000/docs`.

## API Endpoints

- `POST /upload`: Upload a document for forensics analysis.
- `GET /health`: Health check endpoint.
