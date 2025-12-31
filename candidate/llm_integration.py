import os
import json
import logging
from functools import lru_cache
from dotenv import load_dotenv
from PyPDF2 import PdfReader
import numpy as np
from sentence_transformers import SentenceTransformer
from transformers import pipeline, AutoModelForSeq2SeqLM, AutoTokenizer

# Set up logging
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class FreeModelManager:
    _instance = None
    _embed = None
    _sentiment_analyzer = None
    _summarizer = None
    _qa_model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FreeModelManager, cls).__new__(cls)
            try:
                # Sentence embedding model
                cls._embed = SentenceTransformer('all-MiniLM-L6-v2')
                
                # Sentiment analysis
                cls._sentiment_analyzer = pipeline(
                    "sentiment-analysis", 
                    model="distilbert-base-uncased-finetuned-sst-2-english"
                )
                
                # Summarization model
                cls._summarizer = pipeline(
                    "summarization",
                    model="facebook/bart-large-cnn"
                )
                
                # Question answering model (for evaluation)
                cls._qa_model = pipeline(
                    "question-answering",
                    model="distilbert-base-cased-distilled-squad"
                )
                
            except Exception as e:
                logger.error(f"Error loading free models: {e}")
        return cls._instance

    @property
    def embed(self):
        return self._embed

    @property
    def sentiment_analyzer(self):
        return self._sentiment_analyzer

    @property
    def summarizer(self):
        return self._summarizer

    @property
    def qa_model(self):
        return self._qa_model

@lru_cache(maxsize=100)
def extract_text_from_file(file_path):
    try:
        if file_path.lower().endswith('.pdf'):
            with open(file_path, 'rb') as file:
                reader = PdfReader(file)
                text = ""
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                return text if text.strip() else None
        else:
            # For other file types (docx, txt), use simple file reading
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                return file.read()
    except Exception as e:
        logger.error(f"Error extracting text: {e}")
        return None

def generate_questions_from_resume(resume_text, interview_type, difficulty, job_title=None):
    if not resume_text:
        return None
    
    try:
        model = FreeModelManager()
        
        # First summarize the resume
        summary = model.summarizer(
            resume_text,
            max_length=150,
            min_length=30,
            do_sample=False
        )[0]['summary_text']
        
        # Generate questions using a prompt-based approach
        prompt = f"""
        Generate 5 {interview_type} interview questions for a {difficulty} level candidate.
        Resume Summary: {summary}
        {f"Job Title: {job_title}" if job_title else ""}
        Return the questions as a JSON array.
        Example: ["Question 1", "Question 2"]
        """
        
        # Use the summarization model to generate questions
        questions = model.summarizer(
            prompt,
            max_length=200,
            min_length=50,
            do_sample=True,
            num_beams=4
        )[0]['summary_text']
        
        # Simple parsing of the output
        try:
            questions = json.loads(questions.strip())
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            questions = [q.strip() for q in questions.split('\n') if q.strip()]
            questions = [q[3:] if q.startswith('- ') else q for q in questions]
        
        return questions[:10]  # Return max 10 questions
    
    except Exception as e:
        logger.error(f"Error generating questions: {e}")
        # Fallback questions
        return [
            "Tell me about yourself",
            "What are your strengths?",
            "What are your weaknesses?",
            "Why do you want this job?",
            "Where do you see yourself in 5 years?"
        ]

def evaluate_answer(question, answer, resume_text=None):
    try:
        model = FreeModelManager()
        
        # Calculate similarity if resume text is provided
        similarity_score = 0
        if resume_text and model.embed:
            embeddings = model.embed.encode([question, answer, resume_text[:5000]])
            similarity_score = float(np.dot(embeddings[1], embeddings[2]) * 50 + 50)  # Scale to 0-100
        
        # Get sentiment analysis
        sentiment = model.sentiment_analyzer(answer[:512])[0]  # Limit to model max length
        
        # Generate feedback
        feedback = {
            "score": min(100, max(10, int(similarity_score * 0.6 + sentiment['score'] * 40))),
            "feedback": f"Your answer was {sentiment['label'].lower()} (confidence: {sentiment['score']:.2f}). " +
                       f"Relevance to resume: {similarity_score:.1f}/100",
            "technical_accuracy": similarity_score > 60,
            "communication_quality": min(5, max(1, int(sentiment['score'] * 5))),
            "suggested_improvements": [
                "Provide more specific examples" if similarity_score < 60 else "",
                "Speak more confidently" if sentiment['score'] < 0.7 else ""
            ]
        }
        
        return feedback
    
    except Exception as e:
        logger.error(f"Error evaluating answer: {e}")
        return {
            "score": 50,
            "feedback": "Evaluation failed. Please try again.",
            "technical_accuracy": False,
            "communication_quality": 3,
            "suggested_improvements": []
        }