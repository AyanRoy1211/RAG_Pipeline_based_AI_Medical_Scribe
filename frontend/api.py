from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import tempfile

# Ensure root project modules are importable when running from frontend/
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from pipelines.transcriber import transcribe_audio
from pipelines.vision_parser import parse_prescription
from pipelines.soap_generator import generate_soap_note
from pipelines.drug_interaction import check_drug_interactions
from pipelines.rag_query import query_knowledge_base
from ingestion.ingest import ingest_pdf

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

@app.route('/api/ask-question', methods=['POST'])
def ask_question():
    try:
        question = request.form.get('question')
        pdf_file = request.files.get('pdf_file')

        if not question:
            return jsonify({'error': 'Question is required'}), 400

        collection = "medical_knowledge"

        # If PDF is uploaded, ingest it first
        if pdf_file:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                pdf_file.save(tmp.name)
                try:
                    chunk_count = ingest_pdf(tmp.name, collection_name="patient_docs")
                    collection = "patient_docs"
                except Exception as e:
                    return jsonify({'error': f'Failed to process PDF: {str(e)}'}), 500
                finally:
                    os.unlink(tmp.name)

        # Get streaming response
        response_text = ""
        for chunk in query_knowledge_base(question, collection):
            response_text += chunk

        return jsonify({
            'answer': response_text,
            'collection': collection
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/parse-prescription', methods=['POST'])
def api_parse_prescription():
    try:
        image_file = request.files.get('image')

        if not image_file:
            return jsonify({'error': 'Image file is required'}), 400

        with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
            image_file.save(tmp.name)
            try:
                result = parse_prescription(tmp.name)
                return jsonify(result)
            except Exception as e:
                return jsonify({'error': f'Failed to parse prescription: {str(e)}'}), 500
            finally:
                os.unlink(tmp.name)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/transcribe-audio', methods=['POST'])
def api_transcribe_audio():
    try:
        audio_file = request.files.get('audio')

        if not audio_file:
            return jsonify({'error': 'Audio file is required'}), 400

        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            audio_file.save(tmp.name)
            try:
                # Transcribe audio
                transcript = transcribe_audio(tmp.name)

                # Generate SOAP note
                soap_text = ""
                for chunk in generate_soap_note(transcript):
                    soap_text += chunk

                return jsonify({
                    'transcript': transcript,
                    'soap_note': soap_text
                })
            except Exception as e:
                return jsonify({'error': f'Failed to process audio: {str(e)}'}), 500
            finally:
                os.unlink(tmp.name)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/check-interactions', methods=['POST'])
def api_check_interactions():
    try:
        data = request.get_json()
        drugs = data.get('drugs', [])

        if not drugs or len(drugs) < 2:
            return jsonify({'error': 'At least 2 medications are required'}), 400

        # Get streaming response
        analysis_text = ""
        for chunk in check_drug_interactions(drugs):
            analysis_text += chunk

        return jsonify({
            'analysis': analysis_text,
            'drugs_checked': drugs
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'PulmoScribe API'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)