
import os
import time
from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ==========================================
# CONFIGURATION
# ==========================================

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
CHUNK_SIZE = 20000

MAX_RETRIES = 4
BASE_WAIT_TIME = 2


# ==========================================
# GEMINI CLIENT
# ==========================================

@lru_cache(maxsize=1)
def get_client():

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        raise ValueError(
            "Gemini API key not found. "
            "Please configure GEMINI_API_KEY in your .env file."
        )

    return genai.Client(api_key=api_key)


# ==========================================
# GEMINI API CALL WITH RETRY
# ==========================================

def call_gemini(prompt):

    client = get_client()

    retry_errors = [
        "503",
        "UNAVAILABLE",
        "429",
        "RESOURCE_EXHAUSTED",
        "500",
        "INTERNAL",
        "502",
        "BAD_GATEWAY",
        "504",
        "DEADLINE_EXCEEDED"
    ]

    for attempt in range(MAX_RETRIES):

        try:

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=6000
                )
            )

            if not response.text:
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            return response.text.strip()

        except Exception as error:

            error_message = str(error).upper()

            should_retry = any(
                code in error_message
                for code in retry_errors
            )

            if should_retry and attempt < MAX_RETRIES - 1:

                wait_time = BASE_WAIT_TIME * (2 ** attempt)

                print(
                    f"Gemini API temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

                continue

            if should_retry:
                raise RuntimeError(
                    "Gemini is currently busy or unavailable. "
                    "Please try again after a few minutes."
                ) from error

            raise RuntimeError(
                f"Gemini API error: {error}"
            ) from error

    raise RuntimeError(
        "Unable to generate a response. Please try again."
    )


# ==========================================
# DOCUMENT PROCESSING
# ==========================================

def prepare_document(text):

    if not isinstance(text, str) or not text.strip():
        raise ValueError(
            "Please upload a document or enter some text."
        )

    text = text.strip()

    if len(text) <= CHUNK_SIZE:
        return text

    notes = []

    total_chunks = (
        len(text) + CHUNK_SIZE - 1
    ) // CHUNK_SIZE

    for index, start in enumerate(
        range(0, len(text), CHUNK_SIZE),
        start=1
    ):

        chunk = text[start:start + CHUNK_SIZE]

        prompt = f"""
You are an academic document assistant.

Create accurate and detailed study notes from
the following document section.

Preserve:
- Important facts
- Definitions
- Dates
- Formulas
- Examples
- Main concepts
- Important explanations

Rules:
- Use simple English.
- Do not add outside information.
- Do not invent facts.
- Do not omit important details.

This is section {index} of {total_chunks}.

DOCUMENT SECTION:

{chunk}
"""

        notes.append(call_gemini(prompt))

    return "\n\n".join(notes)


# ==========================================
# 1. SUMMARY GENERATOR
# ==========================================

def summarize_text(text, length="Medium"):

    source = prepare_document(text)

    instructions = {
        "Short": (
            "Write a short summary in 5-8 bullet points."
        ),
        "Medium": (
            "Write a structured summary with headings "
            "and bullet points."
        ),
        "Detailed": (
            "Write a detailed section-wise summary "
            "covering all important concepts."
        )
    }

    if length not in instructions:
        length = "Medium"

    prompt = f"""
You are SmartDoc AI, an intelligent academic
document summarizer.

Summarize the following document.

Requirements:
- Use simple English.
- Preserve important information.
- Do not invent facts.
- Use headings and bullet points where useful.
- Make the summary easy for students to understand.

SUMMARY STYLE:

{instructions[length]}

DOCUMENT:

{source}
"""

    return call_gemini(prompt)


# ==========================================
# 2. KEY POINT EXTRACTOR
# ==========================================

def extract_key_points(text, count=10):

    source = prepare_document(text)

    count = max(1, min(int(count), 30))

    prompt = f"""
You are SmartDoc AI.

Extract the {count} most important points
from the following document.

Instructions:
- Use numbered points.
- Explain each point briefly.
- Highlight important terms.
- Use simple English.
- Avoid irrelevant information.
- Do not invent facts.
- Keep the points useful for exam preparation.

DOCUMENT:

{source}
"""

    return call_gemini(prompt)


# ==========================================
# 3. QUESTION AND ANSWER GENERATOR
# ==========================================

def generate_qa(text, count=10, difficulty="Mixed"):

    source = prepare_document(text)

    count = max(1, min(int(count), 30))

    allowed_difficulties = [
        "Easy",
        "Medium",
        "Hard",
        "Mixed"
    ]

    if difficulty not in allowed_difficulties:
        difficulty = "Mixed"

    prompt = f"""
You are SmartDoc AI, an academic question
and answer generator.

Generate {count} questions and answers
from the supplied document.

Difficulty: {difficulty}

Requirements:

1. Generate useful academic questions.
2. Give a clear answer to each question.
3. Use simple English.
4. Answers must be based on the document.
5. Number all questions.
6. Include important definitions and concepts.
7. Avoid duplicate questions.

Format:

Q1. Write the question here.

Answer:
Write the explanation here.

DOCUMENT:

{source}
"""

    return call_gemini(prompt)


# ==========================================
# 4. MCQ GENERATOR
# ==========================================

def generate_mcqs(text, count=10, difficulty="Mixed"):

    source = prepare_document(text)

    count = max(1, min(int(count), 30))

    allowed_difficulties = [
        "Easy",
        "Medium",
        "Hard",
        "Mixed"
    ]

    if difficulty not in allowed_difficulties:
        difficulty = "Mixed"

    prompt = f"""
You are SmartDoc AI, an academic MCQ generator.

Generate {count} multiple-choice questions
from the supplied document.

Difficulty: {difficulty}

Every question must contain:

A) Option A
B) Option B
C) Option C
D) Option D

Requirements:

1. Only one option should be correct.
2. Provide the correct answer.
3. Provide a short explanation.
4. Use simple English.
5. Questions must be based on the document.
6. Avoid duplicate questions.
7. Do not invent information.

FORMAT:

Q1. Question text?

A) Option A
B) Option B
C) Option C
D) Option D

Correct Answer: B

Explanation: Short explanation.

DOCUMENT:

{source}
"""

    return call_gemini(prompt)


# ==========================================
# 5. DOCUMENT CHATBOT
# ==========================================

def answer_question(text, question):

    if not question or not question.strip():
        raise ValueError(
            "Please enter a question."
        )

    source = prepare_document(text)

    prompt = f"""
You are SmartDoc AI, an intelligent academic
document assistant.

Answer the user's question using ONLY
the supplied document.

Rules:

- Use simple English.
- Give clear explanations.
- Be accurate and helpful.
- Do not guess.
- Do not use outside information.
- If the answer is unavailable, say:

"I could not find this information
in the uploaded document."

DOCUMENT:

{source}

USER QUESTION:

{question.strip()}
"""

    return call_gemini(prompt)


# ==========================================
# END OF GEMINI SERVICE
# ==========================================
