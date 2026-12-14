# SmartDoc AI – AI Study Assistant

SmartDoc AI is an intelligent document assistant developed using Python, Streamlit, and Google Gemini AI. It helps students understand lengthy documents, extract important information, generate questions, and prepare for examinations.

The application allows users to upload PDF documents or paste text and use AI-powered tools to analyze and understand the content.

## Features

- **PDF Upload:** Upload PDF documents and extract their text.
- **Text Input:** Paste document content directly into the application.
- **AI Summarization:** Generate easy-to-understand summaries.
- **Key Point Extraction:** Extract important information from documents.
- **Question & Answer:** Generate questions and answers based on document content.
- **AI Document Chatbot:** Ask questions about uploaded documents.
- **MCQ Generator:** Generate multiple-choice questions for exam preparation.
- **Download Results:** Download generated study material.

## Technologies Used

- Python 3.12
- Streamlit
- Google Gemini API
- PyMuPDF
- Python-dotenv
- ReportLab

## Project Structure

```text
SmartDoc-AI/
│
├── app.py
├── gemini_service.py
├── pdf_utils.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## System Requirements

Before installing the project, make sure your computer has:

- Windows 10 or later
- Python 3.10 or higher
- Internet connection
- Google Gemini API key
- A modern web browser

## Installation Guide

Follow these steps to install and run SmartDoc AI on another computer.

### Step 1: Install Python

Download and install Python from:

https://www.python.org/downloads/

During installation, enable the **Add Python to PATH** option.

Verify the installation:

```powershell
python --version
```

If the `python` command is unavailable on Windows, try:

```powershell
py --version
```

### Step 2: Download the Project

Download or copy the SmartDoc AI project folder to your computer.

Open the project folder in VS Code or Command Prompt.

### Step 3: Create a Virtual Environment

Run:

```powershell
python -m venv venv
```

If you use the Windows Python launcher:

```powershell
py -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

For Command Prompt:

```cmd
venv\Scripts\activate.bat
```

### Step 5: Install Dependencies

Install all required Python libraries:

```powershell
python -m pip install --upgrade pip
```

Then run:

```powershell
pip install -r requirements.txt
```

### Step 6: Configure Google Gemini API

SmartDoc AI uses the Google Gemini API to generate AI-powered responses.

1. Visit https://aistudio.google.com/apikey
2. Sign in with your Google account.
3. Create a Gemini API key.
4. Open the `.env` file in the project folder.
5. Add your API key and model configuration.

Example `.env` file:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-3.5-flash-lite
```

**Important:** Replace `YOUR_GEMINI_API_KEY` with your actual API key. Never share your API key publicly or upload the `.env` file to GitHub.

### Step 7: Run the Application

After installing all dependencies and configuring the API key, execute:

```powershell
streamlit run app.py
```

The application will open in your default browser.

If it does not open automatically, visit:

http://localhost:8501

## How to Use SmartDoc AI

1. Open the SmartDoc AI application.
2. Upload a PDF document or paste text.
3. Select the required feature from the sidebar.
4. Generate summaries, key points, questions, answers, or MCQs.
5. Review the AI-generated results.
6. Download your study material when available.

## Important Notes

- An active internet connection is required for Gemini API requests.
- A valid Gemini API key is required.
- API usage may be subject to Google's usage limits and policies.
- Scanned PDFs containing images rather than selectable text may require OCR support.
- Keep your API key private.

## Troubleshooting

**1. Python is not recognized**

Try:

```powershell
py --version
```

**2. Module not found error**

Install the dependencies again:

```powershell
pip install -r requirements.txt
```

**3. Gemini API key error**

Check that your `.env` file exists and contains a valid API key.

**4. Streamlit command not found**

Run:

```powershell
python -m pip install streamlit
```

Then start the application:

```powershell
python -m streamlit run app.py
```

**5. PDF extraction error**

Make sure the PDF is not corrupted or password-protected and contains readable text.

## Developer Information

**Project Name:** SmartDoc AI – AI Study Assistant

**Project Type:** MCA Academic Project

**Programming Language:** Python

**Framework:** Streamlit

**AI Integration:** Google Gemini API

**Purpose:** To make document reading, understanding, and exam preparation easier with Artificial Intelligence.

---

*SmartDoc AI – Making Learning Smarter with Artificial Intelligence.*