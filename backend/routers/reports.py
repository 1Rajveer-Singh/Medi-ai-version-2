"""
PDF Report Generation and Storage API
Handles PDF creation from analysis results and stores them in Output folder
"""
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import os
from pathlib import Path
import json
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image as RLImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from loguru import logger
import base64
from io import BytesIO

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])

# Output directory configuration
# Use relative path from project root or environment variable
PROJECT_ROOT = Path(__file__).parent.parent.parent
# Explicitly use the user's requested path if not overridden by env var
DEFAULT_OUTPUT_PATH = Path(r"C:\Users\naman\OneDrive\Desktop\Medi-ai-version-2\Output")
OUTPUT_DIR = Path(os.getenv("OUTPUT_PATH", DEFAULT_OUTPUT_PATH if DEFAULT_OUTPUT_PATH.exists() else PROJECT_ROOT / "Output"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Metadata file to track all reports
METADATA_FILE = OUTPUT_DIR / "reports_metadata.json"


# Request Models
class GeneratePDFRequest(BaseModel):
    """Request to generate PDF from analysis results"""
    patient_id: str = Field(..., description="Patient identifier")
    patient_name: str = Field(..., description="Patient name")
    analysis_type: str = Field(..., description="Type of analysis")
    analysis_date: str = Field(..., description="Analysis date")
    analysis_results: Dict[str, Any] = Field(..., description="Complete analysis results")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class ReportMetadata(BaseModel):
    """Report metadata for listing"""
    report_id: str
    filename: str
    patient_id: str
    patient_name: str
    analysis_type: str
    created_at: str
    file_size: int
    file_path: str


# Helper Functions

def load_reports_metadata() -> List[Dict]:
    """Load all reports metadata from JSON file"""
    if not METADATA_FILE.exists():
        return []
    
    try:
        with open(METADATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load metadata: {str(e)}")
        return []


def save_reports_metadata(reports: List[Dict]):
    """Save reports metadata to JSON file"""
    try:
        with open(METADATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(reports, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Failed to save metadata: {str(e)}")


def generate_report_id() -> str:
    """Generate unique report ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"RPT-{timestamp}"


def generate_pdf_report(
    report_id: str,
    patient_id: str,
    patient_name: str,
    analysis_type: str,
    analysis_date: str,
    analysis_results: Dict[str, Any],
    metadata: Dict[str, Any] = None
) -> Path:
    """
    Generate PDF report from analysis results
    """
    # Create filename
    safe_patient_name = patient_name.replace(" ", "_").replace("/", "-")
    filename = f"{report_id}_{safe_patient_name}_{analysis_type}.pdf"
    filepath = OUTPUT_DIR / filename
    
    # Create PDF document
    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=letter,
        rightMargin=0.75*inch,
        leftMargin=0.75*inch,
        topMargin=0.75*inch,
        bottomMargin=0.75*inch
    )
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1e40af'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2563eb'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    normal_style = styles['Normal']
    
    # Title
    elements.append(Paragraph("Medical Analysis Report", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Report Information
    report_info = [
        ['Report ID:', report_id],
        ['Generated:', datetime.now().strftime("%B %d, %Y at %I:%M %p")],
        ['Analysis Type:', analysis_type.replace("_", " ").title()],
    ]
    
    report_table = Table(report_info, colWidths=[2*inch, 4*inch])
    report_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e0e7ff')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(report_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Patient Information
    elements.append(Paragraph("Patient Information", heading_style))
    patient_data = [
        ['Patient ID:', patient_id],
        ['Patient Name:', patient_name],
        ['Analysis Date:', analysis_date],
    ]
    
    if metadata:
        if metadata.get('age'):
            patient_data.append(['Age:', str(metadata['age'])])
        if metadata.get('gender'):
            patient_data.append(['Gender:', metadata['gender']])
    
    patient_table = Table(patient_data, colWidths=[2*inch, 4*inch])
    patient_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#dbeafe')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(patient_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Analysis Results
    elements.append(Paragraph("Analysis Results", heading_style))
    
    # Patient History (if available)
    if 'patient_history' in analysis_results:
        history = analysis_results['patient_history']
        elements.append(Paragraph("Patient History & Context", heading_style))
        
        if 'clinical_summary' in history:
            elements.append(Paragraph(f"<b>Clinical Summary:</b>", normal_style))
            elements.append(Paragraph(history['clinical_summary'], normal_style))
            elements.append(Spacer(1, 0.1*inch))
        
        if 'demographics' in history:
            demographics = history['demographics']
            if 'medical_conditions' in demographics:
                elements.append(Paragraph(f"<b>Medical Conditions:</b>", normal_style))
                for condition in demographics['medical_conditions']:
                    elements.append(Paragraph(f"• {condition}", normal_style))
                elements.append(Spacer(1, 0.1*inch))
    
    # Image Analysis (if available)
    if 'image_analysis' in analysis_results:
        image = analysis_results['image_analysis']
        elements.append(Paragraph("Imaging Analysis", heading_style))
        
        if 'findings' in image:
            elements.append(Paragraph(f"<b>Findings:</b>", normal_style))
            for finding in image['findings']:
                elements.append(Paragraph(f"• {finding}", normal_style))
            elements.append(Spacer(1, 0.1*inch))
        
        if 'confidence' in image:
            elements.append(Paragraph(f"<b>Confidence Score:</b> {image['confidence']*100:.1f}%", normal_style))
            elements.append(Spacer(1, 0.1*inch))
    
    # Drug Safety (if available)
    if 'drug_safety' in analysis_results:
        drug = analysis_results['drug_safety']
        elements.append(Paragraph("Medication Safety Analysis", heading_style))
        
        if 'severity' in drug:
            severity_color = {
                'critical': 'red',
                'major': 'orange',
                'moderate': 'yellow',
                'minor': 'green'
            }.get(drug['severity'].lower(), 'black')
            elements.append(Paragraph(f"<b>Severity Level:</b> <font color='{severity_color}'>{drug['severity'].upper()}</font>", normal_style))
            elements.append(Spacer(1, 0.1*inch))
        
        if 'interactions' in drug and drug['interactions']:
            elements.append(Paragraph(f"<b>Drug Interactions Detected:</b>", normal_style))
            for interaction in drug['interactions']:
                elements.append(Paragraph(f"• {interaction.get('description', 'N/A')}", normal_style))
            elements.append(Spacer(1, 0.1*inch))
        
        if 'recommendations' in drug:
            elements.append(Paragraph(f"<b>Recommendations:</b>", normal_style))
            for rec in drug['recommendations']:
                elements.append(Paragraph(f"• {rec}", normal_style))
            elements.append(Spacer(1, 0.1*inch))
    
    # Research Evidence (if available)
    if 'research_evidence' in analysis_results:
        research = analysis_results['research_evidence']
        elements.append(Paragraph("Supporting Evidence", heading_style))
        
        if 'citations' in research and research['citations']:
            elements.append(Paragraph(f"<b>References:</b>", normal_style))
            for idx, citation in enumerate(research['citations'][:5], 1):  # Limit to 5
                elements.append(Paragraph(f"{idx}. {citation}", normal_style))
            elements.append(Spacer(1, 0.1*inch))
    
    # Overall Summary
    if 'clinical_summary' in analysis_results:
        elements.append(Paragraph("Clinical Summary", heading_style))
        elements.append(Paragraph(analysis_results['clinical_summary'], normal_style))
        elements.append(Spacer(1, 0.1*inch))
    
    # Recommendations
    if 'recommendations' in analysis_results:
        elements.append(Paragraph("Recommendations", heading_style))
        for rec in analysis_results['recommendations']:
            elements.append(Paragraph(f"• {rec}", normal_style))
        elements.append(Spacer(1, 0.1*inch))
    
    # Overall Confidence
    if 'overall_confidence' in analysis_results:
        confidence = analysis_results['overall_confidence'] * 100
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(f"<b>Overall Confidence Score:</b> {confidence:.1f}%", normal_style))
    
    # Footer
    elements.append(Spacer(1, 0.5*inch))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("This report was generated by Meadi-AI Multi-Agent Analysis System", footer_style))
    elements.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", footer_style))
    
    # Build PDF
    doc.build(elements)
    
    return filepath


# API Endpoints

@router.post("/generate-pdf", response_model=ReportMetadata)
async def generate_pdf(request: GeneratePDFRequest):
    """
    Generate PDF report from analysis results and save to Output folder
    """
    try:
        # Generate report ID
        report_id = generate_report_id()
        
        logger.info(f"Generating PDF report {report_id} for patient {request.patient_id}")
        
        # Generate PDF
        filepath = generate_pdf_report(
            report_id=report_id,
            patient_id=request.patient_id,
            patient_name=request.patient_name,
            analysis_type=request.analysis_type,
            analysis_date=request.analysis_date,
            analysis_results=request.analysis_results,
            metadata=request.metadata
        )
        
        # Get file size
        file_size = filepath.stat().st_size
        
        # Create metadata entry
        metadata_entry = {
            'report_id': report_id,
            'filename': filepath.name,
            'patient_id': request.patient_id,
            'patient_name': request.patient_name,
            'analysis_type': request.analysis_type,
            'created_at': datetime.now().isoformat(),
            'file_size': file_size,
            'file_path': str(filepath)
        }
        
        # Load existing metadata, add new entry, save
        all_reports = load_reports_metadata()
        all_reports.insert(0, metadata_entry)  # Add to beginning (newest first)
        save_reports_metadata(all_reports)
        
        logger.info(f"PDF report generated successfully: {filepath.name}")
        
        return ReportMetadata(**metadata_entry)
        
    except Exception as e:
        logger.error(f"Failed to generate PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF: {str(e)}")


@router.get("/list", response_model=List[ReportMetadata])
async def list_reports(
    limit: int = 100,
    patient_id: Optional[str] = None,
    analysis_type: Optional[str] = None
):
    """
    List all PDF reports from Output folder
    """
    try:
        # Load metadata
        all_reports = load_reports_metadata()
        
        # Scan directory for PDFs
        pdf_files = list(OUTPUT_DIR.glob("*.pdf"))
        
        # Create a map of filename to metadata
        metadata_map = {r['filename']: r for r in all_reports}
        
        # Check for new files
        new_reports = []
        for pdf_file in pdf_files:
            if pdf_file.name not in metadata_map:
                # Create dummy metadata for untracked file
                stat = pdf_file.stat()
                report_id = f"EXT-{int(stat.st_mtime)}"
                
                # Try to parse filename for info: ID_Name_Type.pdf
                parts = pdf_file.stem.split('_')
                p_id = parts[0] if len(parts) > 0 else "Unknown"
                p_name = parts[1] if len(parts) > 1 else "Unknown"
                a_type = parts[2] if len(parts) > 2 else "manual_upload"
                
                new_entry = {
                    'report_id': report_id,
                    'filename': pdf_file.name,
                    'patient_id': p_id,
                    'patient_name': p_name,
                    'analysis_type': a_type,
                    'created_at': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'file_size': stat.st_size,
                    'file_path': str(pdf_file)
                }
                new_reports.append(new_entry)
                all_reports.append(new_entry)
        
        # If we found new files, update metadata file (optional, but good for consistency)
        if new_reports:
            save_reports_metadata(all_reports)
            
        # Filter by patient_id if provided
        if patient_id:
            all_reports = [r for r in all_reports if r['patient_id'] == patient_id]
        
        # Filter by analysis_type if provided
        if analysis_type:
            all_reports = [r for r in all_reports if r['analysis_type'] == analysis_type]
        
        # Sort by created_at desc
        all_reports.sort(key=lambda x: x['created_at'], reverse=True)
        
        # Limit results
        all_reports = all_reports[:limit]
        
        return [ReportMetadata(**r) for r in all_reports]
        
    except Exception as e:
        logger.error(f"Failed to list reports: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to list reports: {str(e)}")


@router.get("/download/{report_id}")
async def download_report(report_id: str):
    """
    Download a specific PDF report
    """
    try:
        all_reports = load_reports_metadata()
        report = next((r for r in all_reports if r['report_id'] == report_id), None)
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        filepath = Path(report['file_path'])
        
        if not filepath.exists():
            raise HTTPException(status_code=404, detail="Report file not found")
        
        return FileResponse(
            path=str(filepath),
            filename=report['filename'],
            media_type='application/pdf'
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to download report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to download report: {str(e)}")


@router.delete("/delete/{report_id}")
async def delete_report(report_id: str):
    """
    Delete a PDF report
    """
    try:
        all_reports = load_reports_metadata()
        report = next((r for r in all_reports if r['report_id'] == report_id), None)
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        # Delete file
        filepath = Path(report['file_path'])
        if filepath.exists():
            filepath.unlink()
        
        # Remove from metadata
        all_reports = [r for r in all_reports if r['report_id'] != report_id]
        save_reports_metadata(all_reports)
        
        logger.info(f"Report {report_id} deleted successfully")
        
        return {"message": "Report deleted successfully", "report_id": report_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete report: {str(e)}")


@router.get("/stats")
async def get_report_stats():
    """
    Get statistics about saved reports
    """
    try:
        all_reports = load_reports_metadata()
        
        total_reports = len(all_reports)
        total_size = sum(r['file_size'] for r in all_reports)
        
        # Count by analysis type
        type_counts = {}
        for report in all_reports:
            analysis_type = report['analysis_type']
            type_counts[analysis_type] = type_counts.get(analysis_type, 0) + 1
        
        return {
            'total_reports': total_reports,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'by_analysis_type': type_counts,
            'output_directory': str(OUTPUT_DIR)
        }
        
    except Exception as e:
        logger.error(f"Failed to get stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


# Export router
__all__ = ['router']
