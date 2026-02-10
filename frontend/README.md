# Document Forensics Frontend

React + Vite frontend for the Document Forensics Tool.

## Features

- **File Upload**: Drag and drop PDF or Image files.
- **Analysis Dashboard**:
    - **Verdict**: Quick assessment (Tampered/Safe).
    - **Confidence Score**: Probability of manipulation.
    - **AI Reason**: Natural language explanation of findings.
    - **Heatmaps**: Visual overlay of manipulated regions.
    - **Anomaly Flags**: List of specific issues detected.

## Setup

1.  **Install Dependencies**:
    ```bash
    npm install
    ```

## Development

Start the development server:

```bash
npm run dev
```

The application will launch at `http://localhost:5173`.

## Configuration

The API URL is currently configured to point to `http://localhost:8000` by default.
