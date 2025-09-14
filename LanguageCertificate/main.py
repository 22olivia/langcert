#!/usr/bin/env python3
"""
Flask Web Server for IAESTE Certificate Generator

Beautiful web interface for generating language certificates.
"""

from flask import Flask, render_template, request, send_file, flash, jsonify
from certificate_generator import CertificateGenerator
import os
import tempfile
from pathlib import Path
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Template path
TEMPLATE_PATH = "Template.pdf"

@app.route('/')
def index():
    """Serve the main certificate generation form."""
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_certificate():
    """Generate and download certificate."""
    try:
        # Get form data
        user_data = {
            'first_name': request.form.get('first_name', '').strip(),
            'surname': request.form.get('surname', '').strip(),
            'nationality': request.form.get('nationality', '').strip(),
            'study_course': request.form.get('study_course', '').strip()
        }
        
        # Validate required fields
        if not all(user_data.values()):
            return jsonify({'error': 'All fields are required'}), 400
        
        # Check if template exists
        if not Path(TEMPLATE_PATH).exists():
            return jsonify({'error': 'Certificate template not found'}), 500
        
        # Generate safe filename
        safe_surname = user_data['surname'].replace(' ', '_').replace('/', '_')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"IAESTE_Certificate_{safe_surname}_{timestamp}.pdf"
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            temp_path = tmp_file.name
        
        # Generate certificate
        generator = CertificateGenerator(TEMPLATE_PATH)
        success = generator.generate_certificate(user_data, temp_path)
        
        if success:
            return send_file(
                temp_path,
                as_attachment=True,
                download_name=filename,
                mimetype='application/pdf'
            )
        else:
            return jsonify({'error': 'Failed to generate certificate'}), 500
            
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'template_exists': Path(TEMPLATE_PATH).exists()})

if __name__ == '__main__':
    # Check if template exists on startup
    if not Path(TEMPLATE_PATH).exists():
        print(f"Warning: Template file not found: {TEMPLATE_PATH}")
        print("Please ensure the template PDF is in the same directory.")
    
    print("Starting IAESTE Certificate Generator Web Server...")
    print("Access the application at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=9000)