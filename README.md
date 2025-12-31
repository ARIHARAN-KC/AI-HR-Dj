# AI-HR-DJ: InterviewIQ

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

**InterviewIQ** is an AI-powered interview coaching platform designed to help professionals master their job interviews. It provides personalized feedback, industry-specific practice questions, and real-world scenario simulations through video, audio, or text modes. Built with Django and advanced ML models, it analyzes responses for content, clarity, confidence, and more, adapting to user needs for optimal preparation.

Whether you're a junior developer or a senior executive, InterviewIQ equips you with tools like STAR method coaching, progress tracking, and behavioral analysis to land your dream job. Trusted by over 5,000 professionals at top companies like Google, Microsoft, Amazon, Apple, Facebook, and Netflix.

![Home Page](img/image-1.png)

## Features

- **AI-Powered Analysis**: Advanced AI evaluates responses for content, clarity, confidence, and delivery, with instant detailed feedback.
- **Industry-Specific Prep**: Thousands of tailored questions across 100+ industries, from technical to behavioral and case studies.
- **Progress Tracking**: Visual dashboards to monitor improvement across key metrics.
- **Multi-Mode Practice**: Video (with facial/body language analysis), Audio (voice tone/speech clarity), or Text (content structure) interviews.
- **Behavioral Coaching**: Guided STAR method practice and technique mastery.
- **Success Stories & Testimonials**: Real user experiences to inspire and inform.
- **Accessibility-First Design**: WCAG 2.1 AA compliant, with screen reader support, keyboard navigation, and visual adjustments.
- **Custom Resume Integration**: Upload your resume for personalized questions.
- **How It Works**: 3-step process – Choose Path, Practice & Record, Get AI Feedback.

![Features](img/image.png)
![How It Works](img/image-2.png)

## Tech Stack

This project is built with a robust full-stack setup focusing on Django for the backend, TensorFlow and Transformers for AI/ML, and various libraries for media processing and analysis.

### Backend & Framework
- Django 5.2.3
- Django REST Framework 3.16.0
- Channels 4.2.2 (for real-time features)

### AI/ML
- TensorFlow 2.15.0 / TensorFlow-Intel 2.15.0 / TensorFlow-CPU 2.19.0
- Transformers 4.36.2
- Sentence-Transformers 2.2.2
- Hugging Face Hub 0.19.4
- Scikit-Learn 1.7.0
- NLTK 3.9.1
- SpeechRecognition 3.8.1
- gTTS 2.5.4

### Data Processing & File Handling
- PDFMiner.six 20250506
- PDFPlumber 0.11.7
- PyPDF2 3.0.1
- PyPDFium2 4.30.1
- Docx2txt 0.9
- Python-PPTX 0.6.23
- Pillow 11.3.0 (image processing)

### Database & Deployment
- Psycopg2-Binary 2.9.10 (PostgreSQL)
- DJ-Database-URL 3.0.1
- Gunicorn 23.0.0
- Whitenoise 6.9.0 (static files)

### Utilities & Others
- NumPy 1.26.4 / SciPy 1.16.0
- Requests 2.32.4
- BeautifulSoup4 4.8.2
- Python-Dotenv 1.1.1
- And more (full list in `requirements.txt`)

For a complete list of dependencies, see [requirements.txt](requirements.txt).

## Installation

1. **Clone the Repository**
   ```
   git clone https://github.com/yourusername/ai-hr-dj.git
   cd ai-hr-dj
   ```

2. **Set Up Virtual Environment**
   ```
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```
   pip install -r requirements.txt
   ```

4. **Environment Variables**
   Create a `.env` file in the root directory:
   ```
   SECRET_KEY=your_django_secret_key
   DEBUG=True
   DATABASE_URL=postgresql://user:pass@localhost/dbname
   # Add other keys for AI services (e.g., Hugging Face token)
   ```

5. **Database Setup**
   ```
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Run the Server**
   ```
   python manage.py runserver
   ```
   Access the app at `http://localhost:8000`.

## Usage

### Getting Started
- **Home Page**: Sign up for a free trial or demo. Explore features and trusted companies.
- **Dashboard**: Track interviews, scores, and progress.
  ![Dashboard](img/image-8.png)

### Practice Interviews
1. **Select Mode**: Choose Video, Audio, or Text.
   ![Interview Types](img/image-9.png)

2. **Setup**: Pick type (Technical/Behavioral/Case/Mixed), industry, difficulty, and upload resume.
   ![Video Setup](img/image-10.png)
   ![Audio Setup](img/image-12.png)
   ![Text Setup](img/image-15.png)

3. **Practice**:
   - **Video**: Record via webcam; get facial/body language feedback.
     ![Video Interview](img/image-11.png)
   - **Audio**: Speak responses; analyze tone/clarity.
     ![Audio Interview](img/image-13.png)
   - **Text**: Type answers; focus on structure.
     ![Text Interview](img/image-14.png)

4. **Feedback**: Receive AI-generated insights post-session.

### FAQ
Common questions covered: Privacy, supported industries, pricing, and custom questions.
![FAQ](img/image-6.png)

### Accessibility
- Screen reader compatible (JAWS, NVDA).
- Keyboard navigation and visual customizations.
![Accessibility](img/image-7.png)

### Additional Pages
- Success Stories: User testimonials.
- Pricing: Plans for individuals/teams (details in-app).

## Screenshots

| Section | Screenshot |
|---------|------------|
| Home Page | ![Home](img/image-1.png) |
| Features | ![Features](img/image.png) |
| How It Works | ![How It Works](img/image-2.png) |
| Dashboard | ![Dashboard](img/image-8.png) |
| Interview Modes | ![Modes](img/image-9.png) |
| Video Setup | ![Video Setup](img/image-10.png) |
| Audio Setup | ![Audio Setup](img/image-12.png) |
| Text Setup | ![Text Setup](img/image-15.png) |
| Video Practice | ![Video Practice](img/image-11.png) |
| Audio Practice | ![Audio Practice](img/image-13.png) |
| Text Practice | ![Text Practice](img/image-14.png) |
| FAQ | ![FAQ](img/image-6.png) |
| Accessibility | ![Accessibility](img/image-7.png) |

## Contributing

Contributions are welcome! If anybody is interested in contributing, it's always welcome. Please follow these steps:

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

For major changes, please open an issue first to discuss.

## Author

**Ariharan KC**  
[LinkedIn](https://www.linkedin.com/in/ariharankc07/)  
Email: ariharankc@gmail.com

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

- **Feedback**: Use the in-app form or email ariharankc@gmail.com

---

© 2025 InterviewIQ. All rights reserved. Built with ❤️ for career success.