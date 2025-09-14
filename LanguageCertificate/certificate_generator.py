#!/usr/bin/env python3
"""
IAESTE Language Certificate Generator

This script generates personalized language certificates by overlaying user data
onto the existing PDF template while preserving the exact design.
"""

import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfWriter, PdfReader
import argparse
import sys
from pathlib import Path


class CertificateGenerator:
    def __init__(self, template_path):
        """Initialize the certificate generator with a template PDF."""
        self.template_path = Path(template_path)
        if not self.template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        # Text field coordinates (x, y) - measured from bottom-left corner
        # These coordinates are based on the visible layout in the template
        self.text_positions = {
            'surname': (150, 680),      # Surname field in the table
            'first_name': (390, 680),   # First name field in the table  
            'nationality': (150, 657),  # Nationality field in the table
            'study_course': (390, 657)  # Study Course field in the table
        }
        
        # Font settings
        self.font_name = "Helvetica"
        self.font_size = 11
    
    def create_text_overlay(self, user_data):
        """Create a PDF overlay with user text data."""
        packet = io.BytesIO()
        
        # Create a new PDF with ReportLab
        can = canvas.Canvas(packet, pagesize=A4)
        can.setFont(self.font_name, self.font_size)
        
        # Add text at specified positions
        if user_data.get('surname'):
            can.drawString(self.text_positions['surname'][0], 
                          self.text_positions['surname'][1], 
                          user_data['surname'])
        
        if user_data.get('first_name'):
            can.drawString(self.text_positions['first_name'][0], 
                          self.text_positions['first_name'][1], 
                          user_data['first_name'])
        
        if user_data.get('nationality'):
            can.drawString(self.text_positions['nationality'][0], 
                          self.text_positions['nationality'][1], 
                          user_data['nationality'])
        
        if user_data.get('study_course'):
            can.drawString(self.text_positions['study_course'][0], 
                          self.text_positions['study_course'][1], 
                          user_data['study_course'])
        
        can.save()
        packet.seek(0)
        return packet
    
    def generate_certificate(self, user_data, output_path):
        """Generate the final certificate by merging template with overlay."""
        try:
            # Create text overlay
            overlay_pdf = self.create_text_overlay(user_data)
            
            # Read the template PDF
            template_reader = PdfReader(self.template_path)
            overlay_reader = PdfReader(overlay_pdf)
            
            # Create output PDF writer
            output_writer = PdfWriter()
            
            # Merge first page of template with overlay
            template_page = template_reader.pages[0]
            overlay_page = overlay_reader.pages[0]
            
            # Merge overlay onto template
            template_page.merge_page(overlay_page)
            output_writer.add_page(template_page)
            
            # Write the final PDF
            with open(output_path, 'wb') as output_file:
                output_writer.write(output_file)
            
            print(f"Certificate generated successfully: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error generating certificate: {str(e)}")
            return False
    
    def adjust_coordinates(self, field_name, x, y):
        """Adjust text position coordinates for fine-tuning."""
        if field_name in self.text_positions:
            self.text_positions[field_name] = (x, y)
            print(f"Updated {field_name} position to ({x}, {y})")
        else:
            print(f"Unknown field: {field_name}")


def main():
    """Command line interface for the certificate generator."""
    parser = argparse.ArgumentParser(description='Generate IAESTE Language Certificate')
    parser.add_argument('--template', 
                       default='Template.pdf',
                       help='Path to the template PDF file')
    parser.add_argument('--surname', required=True, 
                       help='Student surname')
    parser.add_argument('--first-name', required=True,
                       help='Student first name') 
    parser.add_argument('--nationality', required=True,
                       help='Student nationality')
    parser.add_argument('--study-course', required=True,
                       help='Student study course')
    parser.add_argument('--output', 
                       help='Output PDF file path (default: auto-generated)')
    
    args = parser.parse_args()
    
    # Prepare user data
    user_data = {
        'surname': args.surname,
        'first_name': args.first_name,
        'nationality': args.nationality,
        'study_course': args.study_course
    }
    
    # Generate output filename if not specified
    if not args.output:
        safe_surname = args.surname.replace(' ', '_').replace('/', '_')
        args.output = f"IAESTE_Certificate_{safe_surname}.pdf"
    
    try:
        # Create generator and generate certificate
        generator = CertificateGenerator(args.template)
        success = generator.generate_certificate(user_data, args.output)
        
        if success:
            print(f"\nCertificate Details:")
            print(f"- Name: {args.first_name} {args.surname}")
            print(f"- Nationality: {args.nationality}")
            print(f"- Study Course: {args.study_course}")
            print(f"- Output: {args.output}")
        else:
            sys.exit(1)
            
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()