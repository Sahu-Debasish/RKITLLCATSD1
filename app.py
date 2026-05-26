"""
RK InfoTech LLC - Resume Design Dashboard
Flask Backend Application
"""

import os
import json
import uuid
import re
from flask import Flask, request, jsonify, render_template, send_file, send_from_directory
from werkzeug.utils import secure_filename
from resume_processor import ResumeProcessor
from resume_tailor import ResumeTailor

app = Flask(__name__)
app.config['SECRET_KEY'] = 'rkinfotech-resume-secret-2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload-resume', methods=['POST'])
def upload_resume():
    """Upload and parse the main resume"""
    if 'resume' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['resume']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Use PDF, DOCX, or TXT'}), 400
    
    try:
        filename = secure_filename(file.filename)
        unique_id = str(uuid.uuid4())[:8]
        ext = filename.rsplit('.', 1)[1].lower()
        saved_filename = f"{unique_id}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
        file.save(filepath)
        
        # Parse the resume
        processor = ResumeProcessor()
        resume_data = processor.parse_resume(filepath, ext)
        
        return jsonify({
            'success': True,
            'file_id': unique_id,
            'filename': saved_filename,
            'resume_data': resume_data,
            'preview_text': resume_data.get('raw_text', '')[:500] + '...' if len(resume_data.get('raw_text', '')) > 500 else resume_data.get('raw_text', '')
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/tailor-resume', methods=['POST'])
def tailor_resume():
    """Tailor resume to job description"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    filename = data.get('filename')
    job_title = data.get('job_title', '').strip()
    job_description = data.get('job_description', '').strip()
    
    if not filename or not job_title or not job_description:
        return jsonify({'error': 'Missing required fields'}), 400
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'Resume file not found'}), 404
    
    try:
        ext = filename.rsplit('.', 1)[1].lower()
        processor = ResumeProcessor()
        resume_data = processor.parse_resume(filepath, ext)
        
        tailor = ResumeTailor()
        tailored_data = tailor.tailor_resume(resume_data, job_title, job_description)
        
        # Generate output files
        output_id = str(uuid.uuid4())[:8]
        
        # Generate PDF
        pdf_filename = f"tailored_resume_{output_id}.pdf"
        pdf_path = os.path.join(app.config['OUTPUT_FOLDER'], pdf_filename)
        tailor.generate_pdf(tailored_data, pdf_path)
        
        # Generate DOCX
        docx_filename = f"tailored_resume_{output_id}.docx"
        docx_path = os.path.join(app.config['OUTPUT_FOLDER'], docx_filename)
        tailor.generate_docx(tailored_data, docx_path)
        
        return jsonify({
            'success': True,
            'tailored_data': tailored_data,
            'pdf_filename': pdf_filename,
            'docx_filename': docx_filename,
            'changes_made': tailored_data.get('changes_summary', [])
        })
    
    except Exception as e:
        import traceback
        return jsonify({'error': str(e), 'trace': traceback.format_exc()}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    """Download generated resume"""
    safe_filename = secure_filename(filename)
    filepath = os.path.join(app.config['OUTPUT_FOLDER'], safe_filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    return send_file(filepath, as_attachment=True)

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('outputs', exist_ok=True)
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
