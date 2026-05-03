# PulmoScribe - AI Medical Scribe

🏥 **PulmoScribe** is an intelligent healthcare documentation assistant powered by advanced AI models. It provides medical professionals with tools for consultation transcription, prescription parsing, drug interaction checking, and medical Q&A.

## ✨ Features

- **🎙️ Consultation Transcriber** - Convert audio recordings to text and generate SOAP notes
- **📋 Prescription Parser** - Extract information from prescription images using AI vision
- **💊 Drug Interaction Checker** - Analyze potential medication interactions
- **💬 Medical Q&A** - Ask medical questions with AI-powered responses from curated knowledge base
- **📄 Document Ingestion** - Upload and index medical reports for personalized Q&A
- **🌓 Dark/Light Mode** - Modern web interface with theme switching
- **📱 Responsive Design** - Works on desktop and mobile devices

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment (recommended)

### Installation

1. **Clone and setup:**
   ```bash
   git clone <repository-url>
   cd Medical_AI_Scribe
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment variables:**
   Create a `.env` file with your API keys:
   ```env
   OPENROUTER_API_KEY=your_openrouter_key
   GROQ_API_KEY=your_groq_key
   GOOGLE_API_KEY=your_google_key
   ```

4. **Ingest medical knowledge base:**
   ```bash
   python run_ingestion.py
   ```

## 🎯 Usage

### Option 1: Web Interface (Recommended)

1. **Start the web API:**
   ```bash
   cd frontend
   python api.py
   ```
   API runs on `http://localhost:5000`

2. **Serve the frontend:**
   ```bash
   # Option A: Python server
   cd frontend
   python -m http.server 8000

   # Option B: Node.js (if installed)
   cd frontend
   npx serve . -p 8000
   ```

3. **Open in browser:**
   Visit `http://localhost:8000` for the modern web interface

### Optional: Combined launcher

From the project root, you can also use the helper script to start both the API and frontend together:

```bash
python run_web.py
```

## 📁 Project Structure

```
Medical_AI_Scribe/
├── run_web.py                   # Optional helper to start API and frontend together
├── requirements.txt             # Python dependencies
├── run_ingestion.py             # Knowledge base ingestion script
├── README.md                    # This file
├── frontend/                    # Modern web interface
│   ├── index.html               # Main HTML interface
│   ├── styles.css               # Tailwind CSS styles
│   ├── script.js                # Frontend JavaScript
│   ├── api.py                   # Flask API backend
│   └── README.md                # Frontend documentation
├── pipelines/                   # AI processing pipelines
│   ├── transcriber.py           # Audio transcription
│   ├── vision_parser.py         # Image analysis
│   ├── soap_generator.py        # SOAP note generation
│   ├── drug_interaction.py      # Drug interaction analysis
│   ├── rag_query.py             # RAG-based Q&A
│   └── query_router.py          # Query routing logic
├── ingestion/                   # Document ingestion
│   ├── ingest.py                # PDF processing
│   ├── medlineplus_ingest.py    # MedlinePlus data
│   ├── openfda_ingest.py        # OpenFDA data
│   ├── pubmed_ingest.py         # PubMed data
│   └── who_guidelines_ingest.py # WHO guidelines
├── shared/                      # Shared utilities
│   ├── embedder.py              # Text embeddings
│   ├── groq_llm.py              # Groq LLM client
│   ├── llm_client.py            # LLM abstraction
│   └── __init__.py
├── utils/                       # Frontend utilities (Streamlit)
│   ├── styles.py                # CSS styles
│   └── __init__.py
├── knowledge_base/              # Medical knowledge data
├── chroma_store/                # Vector database
├── audio_uploads/               # Temporary audio files
├── uploaded_docs/               # Uploaded documents
└── pipelines/                   # Processing pipelines
```

## 🔧 API Endpoints

The Flask API provides the following endpoints:

- `POST /api/ask-question`       :   Medical Q&A with optional PDF upload
- `POST /api/parse-prescription` :   AI prescription parsing from images
- `POST /api/transcribe-audio`   :  Audio transcription and SOAP generation
- `POST /api/check-interactions` :   Drug interaction analysis
- `GET /health`                  :   Health check

## 🏥 Medical Features

### Consultation Transcriber
- Upload audio recordings (MP3, WAV, M4A)
- Automatic speech-to-text transcription
- AI-generated SOAP notes with proper medical formatting

### Prescription Parser
- Upload prescription images (JPG, PNG)
- AI vision analysis to extract:
  - Patient information
  - Medication details (name, dosage, frequency, duration)
  - Doctor information
  - Special instructions

### Drug Interaction Checker
- Input multiple medications
- AI analysis of potential interactions
- Detailed explanations and warnings

### Medical Q&A
- Ask medical questions in natural language
- Responses from curated medical knowledge base
- Optional PDF upload for personalized answers
- Source citations for transparency

## 🔒 Security & Compliance

- **HIPAA Considerations**    : No patient data is stored permanently
- **API Security**            : Secure API key management
- **Data Privacy**            : Temporary file cleanup
- **Medical Disclaimer**      : All outputs include appropriate medical disclaimers

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for educational and research purposes. Please consult with medical professionals and legal experts before using in clinical settings.

## ⚠️ Medical Disclaimer

**This is NOT a substitute for professional medical advice, diagnosis, or treatment.** Always consult with qualified healthcare providers for medical decisions. The AI outputs are for informational purposes only.

## 🆘 Support

- Check the [Issues](../../issues) page for common problems
- Review the frontend/README.md for web interface setup
- Ensure all API keys are properly configured

---

Built with ❤️ for healthcare professionals