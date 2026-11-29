PROJECT NAME: TRUSTLENS AI

FULL NAME:
Evidence-Grounded Digital Trust and Online Safety Platform

VISION:
To help users identify suspicious social media profiles,
scam messages, phishing URLs and misleading information.

CORE MODULES:
1. Social Media Profile Risk Analysis
2. Message and Text Scam Detection
3. Phishing URL Detection
4. Evidence-Based Fact Verification

CORE PRINCIPLE:
Every assessment must provide understandable reasons.
A prediction must never be presented as conclusive proof.

TECHNOLOGY:
Python, FastAPI, scikit-learn, React and Vite.

DEVELOPMENT APPROACH:
Build, understand, test and document every component
independently before integrating it into the website.

QUICK START (Windows PowerShell):

1. Start the backend in one terminal:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```

2. Start the frontend in another terminal:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

Open the frontend URL printed by Vite (normally http://localhost:5173).
The backend API documentation is available at http://127.0.0.1:8000/docs.