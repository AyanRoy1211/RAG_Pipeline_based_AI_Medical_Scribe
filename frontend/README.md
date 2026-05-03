# PulmoScribe Frontend

A modern, responsive web interface for the AI Medical Scribe system built with HTML, CSS (Tailwind), and JavaScript.

## Features

- 🌓 **Dark/Light Mode Toggle** - Switch between themes with persistent storage
- 📱 **Responsive Design** - Works seamlessly on desktop and mobile devices
- 🎨 **Warm Color Scheme** - Medical-friendly amber/orange color palette
- ⚡ **Real-time Streaming** - Live updates for AI responses
- 📁 **Drag & Drop Uploads** - Easy file uploads with visual feedback
- 💾 **Local Storage** - Persistent history and preferences

## Structure

```
frontend/
├── index.html          # Main HTML interface
├── styles.css          # Custom CSS with Tailwind utilities
├── script.js          # Frontend JavaScript logic
├── api.py             # Flask API backend
└── README.md          # This file
```

## Setup

1. **Install Dependencies:**
   ```bash
   pip install flask flask-cors
   ```

2. **Start the Backend API:**
   ```bash
   cd frontend
   python api.py
   ```
   The API will run on `http://localhost:5000`

3. **Open the Frontend:**
   Open `index.html` in your web browser, or serve it with a local server:
   ```bash
   # Using Python
   python -m http.server 8000

   # Using Node.js
   npx serve . -p 8000
   ```
   Then visit `http://localhost:8000`

## API Endpoints

- `POST /api/ask-question` - Medical Q&A with optional PDF upload
- `POST /api/parse-prescription` - AI prescription parsing
- `POST /api/transcribe-audio` - Audio transcription and SOAP generation
- `POST /api/check-interactions` - Drug interaction analysis
- `GET /health` - Health check endpoint

## Features Overview

### Medical Q&A
- Ask medical questions with AI-powered responses
- Upload patient reports for personalized answers
- Streaming responses with source citations

### Prescription Parser
- Upload prescription images for AI analysis
- Extract patient info, medications, and instructions
- Structured data output with medication tables

### Consultation Transcriber
- Upload audio recordings of medical consultations
- Automatic transcription and SOAP note generation
- Professional medical documentation

### Drug Interaction Checker
- Check potential interactions between medications
- AI-powered analysis with detailed explanations
- Quick-add common medications

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Development

The frontend is built with:
- **Tailwind CSS** for styling
- **Vanilla JavaScript** for interactivity
- **Flask** for the API backend
- **Font Awesome** for icons

## Customization

### Colors
The warm color scheme can be customized in `styles.css`:
```css
:root {
    --primary-amber: #f59e0b;
    --primary-orange: #ea580c;
    --primary-red: #dc2626;
    --primary-purple: #7c3aed;
}
```

### Adding New Features
1. Add new routes in `api.py`
2. Create corresponding HTML sections in `index.html`
3. Add JavaScript handlers in `script.js`
4. Style with Tailwind classes in `styles.css`

## Security Notes

- All API calls include proper error handling
- File uploads are validated and cleaned up
- No sensitive data is stored in local storage
- CORS is enabled for development

## Contributing

1. Follow the existing code structure
2. Use Tailwind CSS classes for styling
3. Add proper error handling
4. Test on multiple devices and browsers
5. Update this README for new features