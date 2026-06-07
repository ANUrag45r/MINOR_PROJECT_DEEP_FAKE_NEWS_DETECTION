# Deep Fake News & Image Detection

This project is an AI Authenticity Checker designed to detect fake news and deepfake images. It features a FastAPI backend and a static frontend.

## Features

- **Fake News Detection**: Analyzes text snippets to determine if they are "Fake News" or "Real News" using the Groq API (Llama-3.3-70b-versatile).
- **Deepfake Image Detection**: Evaluates uploaded images using a custom deep learning model.

## Project Structure

- `backend/`: Contains the FastAPI application logic and API endpoints.
- `frontend/`: Contains the static frontend files (HTML, CSS, JS).
- `Model_1_Fake_news_detection/`: Original fake news model directory (currently utilizing the Groq API instead).
- `Model_2_deep_fake_image/`: Contains the Keras model (`fixed_model.keras`) used for deepfake image detection.

## Setup Instructions

### Prerequisites

- Python 3.8+
- TensorFlow
- FastAPI
- Uvicorn
- Groq API Key

### Installation

1. Clone the repository:
   ```bash
   git clone <repository_url>
   cd minor_project
   ```

2. Install the required dependencies:
   ```bash
   pip install fastapi uvicorn pydantic python-dotenv groq numpy pillow tensorflow python-multipart
   ```

3. Set up environment variables:
   Create a `.env` file in the `backend/` directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

4. Run the application:
   ```bash
   python main.py
   ```
   Or using uvicorn directly:
   ```bash
   uvicorn backend.main:app --reload
   ```

5. Access the web interface:
   Open your browser and navigate to `http://localhost:8000`.
