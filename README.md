# CurricuForge - AI Curriculum Generator

## Prerequisites

1.  **Python 3.8+**: Ensure Python is installed.
2.  **Ollama**: Install from [ollama.com](https://ollama.com/).
3.  **Llama3 Model**: Run `ollama pull llama3` in your terminal.

## Setup

1.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

1.  **Start Ollama**:
    Ensure Ollama is running in the background.
    ```bash
    ollama serve
    ```

2.  **Start Backend**:
    ```bash
    python app.py
    ```

3.  **Access the App**:
    Open your browser and navigate to:
    [http://localhost:5000](http://localhost:5000)

## Features

-   **Generator**: Create curriculums based on course, level, domain, and duration.
-   **Profile**: Save generated curriculums (requires basic login simulation).
-   **Result**: View and download the generated curriculum.
