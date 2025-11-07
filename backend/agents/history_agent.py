"""
History Agent - Patient Context Gathering
Fetches patient demographics, recent labs, and generates clinical summary
"""
from celery import Task
from celery_app import celery_app
from typing import Dict, Any, Optional
import httpx
import os
from datetime import datetime, timedelta
import asyncio
from loguru import logger

class HistoryAgentTask(Task):
    """Custom task class for History Agent with retry logic"""
    autoretry_for = (httpx.HTTPError, ConnectionError)
    retry_kwargs = {'max_retries': 3, 'countdown': 5}
    retry_backoff = True


@celery_app.task(base=HistoryAgentTask, bind=True, name='agents.history_agent.analyze')
def analyze_patient_history(
    self,
    patient_id: str,
    include_labs: bool = True,
    lookback_days: int = 90,
    analysis_id: str = None
) -> Dict[str, Any]:
    """
    Gather comprehensive patient history and context
    
    Args:
        patient_id: Unique patient identifier
        include_labs: Whether to fetch lab results
        lookback_days: Days to look back for historical data
        analysis_id: Parent analysis job ID for tracking
        
    Returns:
        Dict containing history summary, labs, and confidence score
    """
    logger.info(f"[History Agent] Starting analysis for patient: {patient_id}")
    
    try:
        # Update task state
        self.update_state(
            state='PROGRESS',
            meta={'current': 10, 'total': 100, 'status': 'Querying FHIR server...'}
        )
        
        # Step 1: Query FHIR for patient demographics
        demographics = _fetch_patient_demographics(patient_id)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 40, 'total': 100, 'status': 'Fetching lab results...'}
        )
        
        # Step 2: Fetch recent lab results
        labs = []
        if include_labs:
            labs = _fetch_recent_labs(patient_id, lookback_days)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 70, 'total': 100, 'status': 'Generating clinical summary...'}
        )
        
        # Step 3: Generate clinical summary
        clinical_summary = _generate_clinical_summary(demographics, labs)
        
        # Step 4: Calculate confidence based on data availability
        confidence = _calculate_confidence(demographics, labs)
        
        logger.info(f"[History Agent] Completed analysis for patient: {patient_id}")
        
        return {
            'agent': 'history',
            'patient_id': patient_id,
            'analysis_id': analysis_id,
            'status': 'completed',
            'demographics': demographics,
            'labs': labs,
            'clinical_summary': clinical_summary,
            'relevant_labs': _extract_relevant_labs(labs),
            'history_summary': clinical_summary['summary'],
            'confidence': confidence,
            'data_completeness': {
                'demographics': demographics is not None,
                'labs_available': len(labs) > 0,
                'total_labs': len(labs)
            },
            'completed_at': datetime.utcnow().isoformat(),
            'execution_time_ms': self.request.time_elapsed() if hasattr(self.request, 'time_elapsed') else 0
        }
        
    except Exception as e:
        logger.error(f"[History Agent] Error: {str(e)}")
        return {
            'agent': 'history',
            'patient_id': patient_id,
            'analysis_id': analysis_id,
            'status': 'failed',
            'error': str(e),
            'confidence': 0.0,
            'completed_at': datetime.utcnow().isoformat()
        }


def _fetch_patient_demographics(patient_id: str) -> Optional[Dict[str, Any]]:
    """
    Query FHIR server for patient demographics
    """
    fhir_url = os.getenv('FHIR_SERVER_URL', 'http://localhost:8080/fhir')
    
    # Mock data for development (replace with actual FHIR query)
    mock_demographics = {
        'patient_id': patient_id,
        'name': 'John Doe',
        'age': 45,
        'gender': 'male',
        'date_of_birth': '1979-03-15',
        'blood_type': 'O+',
        'allergies': ['Penicillin', 'Sulfa drugs'],
        'chronic_conditions': [
            'Type 2 Diabetes',
            'Hypertension',
            'Hyperlipidemia'
        ],
        'active_medications': [
            'Metformin 1000mg BID',
            'Lisinopril 10mg QD',
            'Atorvastatin 20mg QHS'
        ],
        'last_visit': '2024-12-15',
        'primary_provider': 'Dr. Smith'
    }
    
    try:
        # TODO: Implement actual FHIR query
        # response = httpx.get(f"{fhir_url}/Patient/{patient_id}")
        # return response.json()
        return mock_demographics
    except Exception as e:
        logger.warning(f"FHIR query failed: {e}. Using mock data.")
        return mock_demographics


def _fetch_recent_labs(patient_id: str, lookback_days: int) -> list:
    """
    Fetch recent laboratory results
    """
    # Mock lab results (replace with actual FHIR/EHR query)
    mock_labs = [
        {
            'test_name': 'HbA1c',
            'value': 7.2,
            'unit': '%',
            'reference_range': '4.0-5.6',
            'date': (datetime.utcnow() - timedelta(days=30)).isoformat(),
            'status': 'elevated',
            'category': 'Diabetes Monitoring'
        },
        {
            'test_name': 'Fasting Glucose',
            'value': 135,
            'unit': 'mg/dL',
            'reference_range': '70-100',
            'date': (datetime.utcnow() - timedelta(days=30)).isoformat(),
            'status': 'elevated',
            'category': 'Diabetes Monitoring'
        },
        {
            'test_name': 'Total Cholesterol',
            'value': 198,
            'unit': 'mg/dL',
            'reference_range': '<200',
            'date': (datetime.utcnow() - timedelta(days=60)).isoformat(),
            'status': 'borderline',
            'category': 'Lipid Panel'
        },
        {
            'test_name': 'LDL Cholesterol',
            'value': 125,
            'unit': 'mg/dL',
            'reference_range': '<100',
            'date': (datetime.utcnow() - timedelta(days=60)).isoformat(),
            'status': 'elevated',
            'category': 'Lipid Panel'
        },
        {
            'test_name': 'Creatinine',
            'value': 1.1,
            'unit': 'mg/dL',
            'reference_range': '0.7-1.3',
            'date': (datetime.utcnow() - timedelta(days=45)).isoformat(),
            'status': 'normal',
            'category': 'Renal Function'
        }
    ]
    
    return mock_labs


def _generate_clinical_summary(demographics: Dict, labs: list) -> Dict[str, Any]:
    """
    Generate comprehensive clinical summary
    """
    # Extract key clinical points
    key_points = []
    
    if demographics:
        age = demographics.get('age', 0)
        if age > 60:
            key_points.append(f"Elderly patient ({age} years old)")
        
        if demographics.get('chronic_conditions'):
            key_points.append(f"Active conditions: {', '.join(demographics['chronic_conditions'][:3])}")
        
        if demographics.get('allergies'):
            key_points.append(f"Known allergies: {', '.join(demographics['allergies'])}")
    
    # Analyze labs
    elevated_labs = [lab for lab in labs if lab.get('status') == 'elevated']
    if elevated_labs:
        key_points.append(f"{len(elevated_labs)} elevated lab values requiring attention")
    
    # Generate summary text
    summary_text = (
        f"Patient is a {demographics.get('age', 'unknown')}-year-old {demographics.get('gender', 'unknown')} "
        f"with history of {', '.join(demographics.get('chronic_conditions', ['no significant conditions']))}. "
    )
    
    if elevated_labs:
        summary_text += f"Recent labs show {len(elevated_labs)} abnormal results. "
    
    summary_text += "Patient is on active medication regimen with documented allergies."
    
    return {
        'summary': summary_text,
        'key_points': key_points,
        'risk_factors': _identify_risk_factors(demographics, labs),
        'medication_count': len(demographics.get('active_medications', [])),
        'condition_count': len(demographics.get('chronic_conditions', []))
    }


def _extract_relevant_labs(labs: list) -> Dict[str, Any]:
    """
    Extract most clinically relevant lab results
    """
    relevant = {
        'abnormal_count': len([lab for lab in labs if lab.get('status') in ['elevated', 'low']]),
        'critical_values': [lab for lab in labs if lab.get('status') == 'critical'],
        'recent_trends': {},
        'categories': {}
    }
    
    # Group by category
    for lab in labs:
        category = lab.get('category', 'Other')
        if category not in relevant['categories']:
            relevant['categories'][category] = []
        relevant['categories'][category].append(lab['test_name'])
    
    return relevant


def _identify_risk_factors(demographics: Dict, labs: list) -> list:
    """
    Identify clinical risk factors
    """
    risk_factors = []
    
    # Age-related risks
    age = demographics.get('age', 0)
    if age > 65:
        risk_factors.append('Advanced age (>65 years)')
    
    # Condition-related risks
    conditions = demographics.get('chronic_conditions', [])
    if 'Diabetes' in str(conditions):
        risk_factors.append('Diabetes mellitus with potential complications')
    if 'Hypertension' in str(conditions):
        risk_factors.append('Hypertension requiring monitoring')
    
    # Lab-related risks
    elevated_labs = [lab for lab in labs if lab.get('status') == 'elevated']
    if len(elevated_labs) >= 3:
        risk_factors.append(f'Multiple abnormal lab values ({len(elevated_labs)})')
    
    return risk_factors


def _calculate_confidence(demographics: Optional[Dict], labs: list) -> float:
    """
    Calculate confidence score based on data availability and completeness
    """
    confidence = 0.0
    
    # Demographics contributes 50%
    if demographics:
        if demographics.get('chronic_conditions'):
            confidence += 0.20
        if demographics.get('active_medications'):
            confidence += 0.15
        if demographics.get('allergies'):
            confidence += 0.10
        if demographics.get('age') and demographics.get('gender'):
            confidence += 0.05
    
    # Labs contribute 50%
    if labs:
        # More labs = higher confidence, up to a point
        lab_score = min(len(labs) / 10.0, 0.30)
        confidence += lab_score
        
        # Recent labs are better
        recent_labs = [lab for lab in labs if 
                      (datetime.utcnow() - datetime.fromisoformat(lab['date'])).days < 60]
        if recent_labs:
            confidence += 0.20
    
    return round(min(confidence, 1.0), 2)


# Export for Celery task discovery
__all__ = ['analyze_patient_history']
