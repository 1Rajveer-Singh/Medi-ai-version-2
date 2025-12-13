"""
Multi-Agent Medical Analysis API Routes
FastAPI endpoints for AI-powered comprehensive medical analysis
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends, UploadFile, File
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from celery.result import AsyncResult
from loguru import logger
import io
from PIL import Image
import numpy as np

# Import orchestrator tasks
from agents.orchestrator import (
    orchestrate_comprehensive_analysis,
    orchestrate_image_only_analysis,
    orchestrate_drug_safety_analysis
)
from agents.clinical_agent import analyze_clinical_decision
from agents.research_agent import research_evidence_support

router = APIRouter(prefix="/api/v1/multi-agent", tags=["Multi-Agent Analysis"])


# Request/Response Models

class ComprehensiveAnalysisRequest(BaseModel):
    """Request for comprehensive multi-agent analysis"""
    patient_id: str = Field(..., description="Patient identifier")
    image_s3_path: Optional[str] = Field(None, description="S3/MinIO path to medical image")
    medications: Optional[List[str]] = Field(None, description="Current medications")
    conditions: Optional[List[str]] = Field(None, description="Known medical conditions")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    selected_agents: Optional[List[str]] = Field(None, description="List of agents to run")


class ImageAnalysisRequest(BaseModel):
    """Request for image-only analysis"""
    patient_id: str = Field(..., description="Patient identifier")
    image_s3_path: str = Field(..., description="S3/MinIO path to medical image")
    patient_context: Optional[Dict[str, Any]] = Field(None, description="Patient context")


class DrugSafetyRequest(BaseModel):
    """Request for drug safety analysis"""
    patient_id: str = Field(..., description="Patient identifier")
    medications: List[str] = Field(..., description="Current medications")
    conditions: Optional[List[str]] = Field(None, description="Medical conditions")
    allergies: Optional[List[str]] = Field(None, description="Known allergies")
    age: Optional[int] = Field(None, description="Patient age")


class ClinicalRequest(BaseModel):
    """Request for clinical decision support"""
    patient_id: str = Field(..., description="Patient identifier")
    clinical_context: Dict[str, Any] = Field(..., description="Clinical context")
    medical_history: Optional[Dict[str, Any]] = Field(None, description="Medical history")
    medications: Optional[List[str]] = Field(None, description="Current medications")


class ResearchRequest(BaseModel):
    """Request for research evidence lookup"""
    clinical_findings: List[str] = Field(..., description="Clinical findings to research")
    patient_context: Optional[Dict[str, Any]] = Field(None, description="Patient context")
    patient_id: Optional[str] = Field(None, description="Patient identifier")


class AnalysisStatusResponse(BaseModel):
    """Analysis job status response"""
    analysis_id: str
    status: str  # PENDING, PROGRESS, SUCCESS, FAILURE
    progress: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class AnalysisSubmitResponse(BaseModel):
    """Analysis job submission response"""
    analysis_id: str
    status: str
    message: str
    estimated_time_seconds: int


# Endpoints

@router.post("/analysis/comprehensive", response_model=AnalysisSubmitResponse)
async def submit_comprehensive_analysis(request: ComprehensiveAnalysisRequest):
    """
    Submit comprehensive multi-agent medical analysis
    
    Workflow: History → Image → Drug → Research → Aggregate
    """
    try:
        # Generate unique analysis ID
        analysis_id = str(uuid.uuid4())
        
        logger.info(f"[API] Submitting comprehensive analysis {analysis_id} for patient {request.patient_id}")
        
        # Submit to Celery orchestrator
        task = orchestrate_comprehensive_analysis.apply_async(
            kwargs={
                'analysis_id': analysis_id,
                'patient_id': request.patient_id,
                'image_s3_path': request.image_s3_path,
                'medications': request.medications,
                'conditions': request.conditions,
                'request_metadata': request.metadata,
                'selected_agents': request.selected_agents
            },
            task_id=analysis_id  # Use analysis_id as Celery task_id for easy tracking
        )
        
        logger.info(f"[API] Analysis {analysis_id} submitted to queue")
        
        return AnalysisSubmitResponse(
            analysis_id=analysis_id,
            status='queued',
            message='Comprehensive analysis job submitted successfully',
            estimated_time_seconds=180  # 3 minutes estimate
        )
        
    except Exception as e:
        logger.error(f"[API] Failed to submit comprehensive analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analysis/imaging", response_model=AnalysisSubmitResponse)
async def submit_image_analysis(request: ImageAnalysisRequest):
    """
    Submit image-only analysis (faster, skip other agents)
    """
    try:
        analysis_id = str(uuid.uuid4())
        
        logger.info(f"[API] Submitting image analysis {analysis_id}")
        
        task = orchestrate_image_only_analysis.apply_async(
            kwargs={
                'analysis_id': analysis_id,
                'patient_id': request.patient_id,
                'image_s3_path': request.image_s3_path,
                'patient_context': request.patient_context
            },
            task_id=analysis_id
        )
        
        return AnalysisSubmitResponse(
            analysis_id=analysis_id,
            status='queued',
            message='Image analysis job submitted successfully',
            estimated_time_seconds=60  # 1 minute estimate
        )
        
    except Exception as e:
        logger.error(f"[API] Failed to submit image analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analysis/drug-safety", response_model=AnalysisSubmitResponse)
async def submit_drug_safety_analysis(request: DrugSafetyRequest):
    """
    Submit drug safety check (medication interactions and contraindications)
    """
    try:
        analysis_id = str(uuid.uuid4())
        
        logger.info(f"[API] Submitting drug safety analysis {analysis_id}")
        
        task = orchestrate_drug_safety_analysis.apply_async(
            kwargs={
                'analysis_id': analysis_id,
                'patient_id': request.patient_id,
                'medications': request.medications,
                'conditions': request.conditions,
                'allergies': request.allergies,
                'age': request.age
            },
            task_id=analysis_id
        )
        
        return AnalysisSubmitResponse(
            analysis_id=analysis_id,
            status='queued',
            message='Drug safety analysis job submitted successfully',
            estimated_time_seconds=30  # 30 seconds estimate
        )
        
    except Exception as e:
        logger.error(f"[API] Failed to submit drug safety analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analysis/clinical-decision", response_model=AnalysisSubmitResponse)
async def submit_clinical_analysis(request: ClinicalRequest):
    """
    Submit clinical decision support analysis
    """
    try:
        analysis_id = str(uuid.uuid4())
        logger.info(f"[API] Submitting clinical analysis {analysis_id}")
        
        task = analyze_clinical_decision.apply_async(
            kwargs={
                'patient_id': request.patient_id,
                'clinical_context': request.clinical_context,
                'medical_history': request.medical_history,
                'medications': request.medications,
                'analysis_id': analysis_id
            },
            task_id=analysis_id
        )
        
        return AnalysisSubmitResponse(
            analysis_id=analysis_id,
            status='queued',
            message='Clinical analysis job submitted successfully',
            estimated_time_seconds=45
        )
    except Exception as e:
        logger.error(f"[API] Failed to submit clinical analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analysis/research", response_model=AnalysisSubmitResponse)
async def submit_research_analysis(request: ResearchRequest):
    """
    Submit research evidence analysis
    """
    try:
        analysis_id = str(uuid.uuid4())
        logger.info(f"[API] Submitting research analysis {analysis_id}")
        
        task = research_evidence_support.apply_async(
            kwargs={
                'clinical_findings': request.clinical_findings,
                'patient_context': request.patient_context,
                'analysis_id': analysis_id
            },
            task_id=analysis_id
        )
        
        return AnalysisSubmitResponse(
            analysis_id=analysis_id,
            status='queued',
            message='Research analysis job submitted successfully',
            estimated_time_seconds=60
        )
    except Exception as e:
        logger.error(f"[API] Failed to submit research analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis/{analysis_id}/status", response_model=AnalysisStatusResponse)
async def get_analysis_status(analysis_id: str):
    """
    Check status of submitted analysis job
    
    States:
    - PENDING: Job queued but not started
    - PROGRESS: Job in progress (includes progress metadata)
    - SUCCESS: Job completed successfully
    - FAILURE: Job failed with error
    """
    try:
        # Get Celery task result
        task_result = AsyncResult(analysis_id)
        
        # Build response based on task state
        if task_result.state == 'PENDING':
            return AnalysisStatusResponse(
                analysis_id=analysis_id,
                status='PENDING',
                progress={'message': 'Analysis job queued'}
            )
        
        elif task_result.state == 'PROGRESS':
            return AnalysisStatusResponse(
                analysis_id=analysis_id,
                status='PROGRESS',
                progress=task_result.info  # Contains progress metadata from agents
            )
        
        elif task_result.state == 'SUCCESS':
            return AnalysisStatusResponse(
                analysis_id=analysis_id,
                status='SUCCESS',
                result=task_result.result
            )
        
        elif task_result.state == 'FAILURE':
            return AnalysisStatusResponse(
                analysis_id=analysis_id,
                status='FAILURE',
                error=str(task_result.info)
            )
        
        else:
            return AnalysisStatusResponse(
                analysis_id=analysis_id,
                status=task_result.state,
                progress={'message': f'Unknown state: {task_result.state}'}
            )
        
    except Exception as e:
        logger.error(f"[API] Failed to fetch analysis status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analysis/{analysis_id}/result")
async def get_analysis_result(analysis_id: str):
    """
    Get final result of completed analysis
    """
    try:
        task_result = AsyncResult(analysis_id)
        
        if task_result.state != 'SUCCESS':
            raise HTTPException(
                status_code=400,
                detail=f"Analysis not completed yet. Current state: {task_result.state}"
            )
        
        return {
            'analysis_id': analysis_id,
            'status': 'completed',
            'result': task_result.result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[API] Failed to fetch analysis result: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/analysis/{analysis_id}")
async def cancel_analysis(analysis_id: str):
    """
    Cancel running analysis job
    """
    try:
        task_result = AsyncResult(analysis_id)
        
        if task_result.state in ['SUCCESS', 'FAILURE']:
            return {
                'analysis_id': analysis_id,
                'message': f'Analysis already completed with state: {task_result.state}'
            }
        
        # Revoke task
        task_result.revoke(terminate=True)
        
        logger.info(f"[API] Analysis {analysis_id} cancelled")
        
        return {
            'analysis_id': analysis_id,
            'status': 'cancelled',
            'message': 'Analysis job cancelled successfully'
        }
        
    except Exception as e:
        logger.error(f"[API] Failed to cancel analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Demo/Testing Endpoints

@router.post("/demo/comprehensive")
async def demo_comprehensive_analysis():
    """
    Demo endpoint with mock data for testing
    """
    demo_request = ComprehensiveAnalysisRequest(
        patient_id="DEMO_12345",
        image_s3_path="s3://medical-images/demo/chest-xray-001.dcm",
        medications=["Metformin 1000mg", "Lisinopril 10mg", "Atorvastatin 20mg"],
        conditions=["Type 2 Diabetes", "Hypertension", "Hyperlipidemia"],
        metadata={'demo': True, 'source': 'frontend_demo'}
    )
    
    return await submit_comprehensive_analysis(demo_request)


@router.post("/demo/imaging")
async def demo_image_analysis():
    """
    Demo endpoint for image analysis
    """
    demo_request = ImageAnalysisRequest(
        patient_id="DEMO_12345",
        image_s3_path="s3://medical-images/demo/chest-xray-001.dcm",
        patient_context={'age': 45, 'gender': 'male'}
    )
    
    return await submit_image_analysis(demo_request)


@router.post("/demo/drug-safety")
async def demo_drug_safety():
    """
    Demo endpoint for drug safety check
    """
    demo_request = DrugSafetyRequest(
        patient_id="DEMO_12345",
        medications=["Warfarin 5mg", "Aspirin 81mg", "Metformin 1000mg"],
        conditions=["Atrial Fibrillation", "Type 2 Diabetes"],
        allergies=["Penicillin"],
        age=68
    )
    
    return await submit_drug_safety_analysis(demo_request)


@router.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring
    """
    return {
        'status': 'healthy',
        'service': 'multi-agent-analysis-api',
        'timestamp': datetime.utcnow().isoformat()
    }


@router.get("/agents/status")
async def get_agents_status():
    """
    Get status of all AI agents
    """
    return {
        "system_status": "active",
        "agents": {
            "orchestrator": "active",
            "image_analysis": "active",
            "drug_safety": "active",
            "clinical_decision": "active",
            "research": "active",
            "history": "active"
        },
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/demo/patient-data")
async def get_demo_patient_data():
    """
    Generate demo patient data
    """
    return {
        "demo_patient": {
            "patient_id": "DEMO-2024-001",
            "demographics": {
                "age": 58,
                "gender": "Male",
                "ethnicity": "Hispanic"
            },
            "symptoms": ["Chest pain", "Shortness of breath", "Fatigue"],
            "medical_history": {
                "current_conditions": ["Hypertension", "Type 2 Diabetes"],
                "past_surgeries": ["Appendectomy (2010)"],
                "family_history": ["Father: Myocardial Infarction at 65"]
            },
            "medications": [
                {"name": "Lisinopril", "dosage": "10mg", "frequency": "Daily"},
                {"name": "Metformin", "dosage": "500mg", "frequency": "Twice daily"}
            ],
            "lab_results": {
                "HbA1c": {"value": 7.2, "unit": "%"},
                "BP": {"value": "145/90", "unit": "mmHg"}
            }
        }
    }


@router.post("/demo/comprehensive-analysis")
async def demo_comprehensive_analysis_alias():
    """
    Alias for demo comprehensive analysis
    """
    return await demo_comprehensive_analysis()


@router.post("/preview/dicom")
async def preview_dicom(file: UploadFile = File(...)):
    """
    Convert DICOM to PNG for preview
    """
    try:
        contents = await file.read()
        
        # Try to load with pydicom
        import pydicom
        
        with io.BytesIO(contents) as bio:
            dcm = pydicom.dcmread(bio)
            pixel_array = dcm.pixel_array.astype(float)
            
            # Normalize
            if pixel_array.max() > 0:
                pixel_array = (pixel_array / pixel_array.max() * 255).astype(np.uint8)
            else:
                pixel_array = pixel_array.astype(np.uint8)
                
            # Convert to image
            img = Image.fromarray(pixel_array)
            
            # Save to buffer
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            return Response(content=buf.getvalue(), media_type="image/png")
            
    except Exception as e:
        logger.error(f"DICOM preview failed: {e}")
        # Return a placeholder error image or raise
        raise HTTPException(status_code=500, detail=f"Failed to process DICOM: {str(e)}")

# Export router
__all__ = ['router']
