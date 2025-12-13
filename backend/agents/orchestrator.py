"""
Orchestrator Agent - Coordinates Multi-Agent Analysis Workflow
Main entry point for comprehensive medical analysis
"""
from celery import group, chain, chord
from celery_app import celery_app
from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger
import json
from pathlib import Path

# Import all agent tasks
from agents.history_agent import analyze_patient_history
from agents.image_agent import analyze_medical_image
from agents.drug_agent import analyze_drug_safety
from agents.research_agent import research_evidence_support
from agents.clinical_agent import analyze_clinical_decision


@celery_app.task(bind=True, name='agents.orchestrator.comprehensive_analysis')
def orchestrate_comprehensive_analysis(
    self,
    analysis_id: str,
    patient_id: str,
    image_s3_path: str = None,
    medications: List[str] = None,
    conditions: List[str] = None,
    request_metadata: Dict[str, Any] = None,
    selected_agents: List[str] = None
) -> Dict[str, Any]:
    """
    Orchestrate full multi-agent analysis workflow
    
    Workflow:
    1. History Agent - Gather patient context
    2. Image Agent - Analyze medical images (parallel if multiple)
    3. Drug Agent - Check medication safety (uses history context)
    4. Research Agent - Find supporting evidence (conditional, based on findings)
    5. Aggregate and finalize results
    
    Args:
        analysis_id: Unique analysis job ID
        patient_id: Patient identifier
        image_s3_path: S3/MinIO path to medical image
        medications: List of current medications
        conditions: List of known conditions
        request_metadata: Additional request context
        selected_agents: List of agents to run (default: all)
        
    Returns:
        Aggregated results from all agents
    """
    logger.info(f"[Orchestrator] Starting comprehensive analysis {analysis_id} for patient {patient_id}")
    
    # Default to all agents if not specified
    if not selected_agents:
        selected_agents = ['history', 'image', 'drug', 'clinical', 'research']
    
    try:
        self.update_state(
            state='PROGRESS',
            meta={
                'current': 5,
                'total': 100,
                'status': 'Initializing multi-agent workflow...',
                'agents_completed': [],
                'agents_pending': selected_agents
            }
        )
        
        # PHASE 1: Patient History (Foundation)
        history_result = {}
        if 'history' in selected_agents:
            logger.info(f"[Orchestrator] Phase 1: Gathering patient history")
            self.update_state(
                state='PROGRESS',
                meta={'current': 15, 'total': 100, 'status': 'Gathering patient history...'}
            )
            
            history_result = analyze_patient_history.apply_async(
                kwargs={
                    'patient_id': patient_id,
                    'analysis_id': analysis_id,
                    'lookback_days': 90
                }
            ).get(timeout=60)  # 60 second timeout
            
            save_agent_data('history', history_result, patient_id)
            logger.info(f"[Orchestrator] History Agent completed with confidence {history_result.get('confidence', 0)}")
        
        # PHASE 2: Image Analysis (if provided)
        image_result = None
        if 'image' in selected_agents and image_s3_path:
            logger.info(f"[Orchestrator] Phase 2: Analyzing medical image")
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': 35,
                    'total': 100,
                    'status': 'Analyzing medical images...',
                    'agents_completed': ['history']
                }
            )
            
            image_result = analyze_medical_image.apply_async(
                kwargs={
                    'image_s3_path': image_s3_path,
                    'patient_context': {
                        'patient_id': patient_id,
                        'age': history_result.get('demographics', {}).get('age'),
                        'conditions': conditions or []
                    },
                    'analysis_id': analysis_id
                }
            ).get(timeout=120)  # 2 minute timeout for image processing
            
            save_agent_data('image', image_result, patient_id)
            logger.info(f"[Orchestrator] Image Agent completed with confidence {image_result.get('confidence', 0)}")
        
        # PHASE 3: Drug Safety Analysis (parallel - uses history context)
        drug_result = None
        if 'drug' in selected_agents and medications:
            logger.info(f"[Orchestrator] Phase 3: Analyzing drug safety")
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': 60,
                    'total': 100,
                    'status': 'Checking medication safety...',
                    'agents_completed': ['history', 'image']
                }
            )
            
            # Extract conditions from history if not provided
            if not conditions:
                conditions = history_result.get('demographics', {}).get('medical_conditions', [])
            
            # Extract allergies from history
            allergies = history_result.get('demographics', {}).get('allergies', [])
            
            drug_result = analyze_drug_safety.apply_async(
                kwargs={
                    'medications': medications,
                    'patient_conditions': conditions,
                    'allergies': allergies,
                    'age': history_result.get('demographics', {}).get('age'),
                    'analysis_id': analysis_id
                }
            ).get(timeout=60)
            
            save_agent_data('drug', drug_result, patient_id)
            logger.info(f"[Orchestrator] Drug Agent completed - {drug_result.get('severity', 'none')} issues found")
        
        # PHASE 3.5: Clinical Decision Support
        clinical_result = None
        if 'clinical' in selected_agents:
            logger.info(f"[Orchestrator] Phase 3.5: Clinical Decision Support")
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': 70,
                    'total': 100,
                    'status': 'Running clinical decision support...',
                    'agents_completed': ['history', 'image', 'drug']
                }
            )
            
            clinical_result = analyze_clinical_decision.apply_async(
                kwargs={
                    'patient_id': patient_id,
                    'clinical_context': history_result.get('demographics', {}),
                    'medical_history': history_result.get('demographics', {}),
                    'medications': medications,
                    'analysis_id': analysis_id
                }
            ).get(timeout=60)
            
            save_agent_data('clinical', clinical_result, patient_id)
            logger.info(f"[Orchestrator] Clinical Agent completed")
        
        # PHASE 4: Research Evidence (conditional - only if significant findings)
        research_result = None
        should_run_research = _should_run_research_agent(image_result, drug_result)
        
        if 'research' in selected_agents and should_run_research:
            logger.info(f"[Orchestrator] Phase 4: Searching research evidence")
            self.update_state(
                state='PROGRESS',
                meta={
                    'current': 80,
                    'total': 100,
                    'status': 'Searching medical literature...',
                    'agents_completed': ['history', 'image', 'drug']
                }
            )
            
            # Extract clinical findings for research query
            clinical_findings = _extract_clinical_findings(image_result, drug_result, history_result)
            
            research_result = research_evidence_support.apply_async(
                kwargs={
                    'clinical_findings': clinical_findings,
                    'patient_context': history_result.get('demographics', {}),
                    'analysis_id': analysis_id
                }
            ).get(timeout=90)
            
            save_agent_data('research', research_result, patient_id)
            logger.info(f"[Orchestrator] Research Agent completed - {len(research_result.get('evidence', []))} evidence items found")
        
        # PHASE 5: Aggregate Results
        logger.info(f"[Orchestrator] Phase 5: Aggregating results")
        self.update_state(
            state='PROGRESS',
            meta={'current': 95, 'total': 100, 'status': 'Finalizing comprehensive analysis...'}
        )
        
        aggregated_results = _aggregate_agent_results(
            analysis_id=analysis_id,
            patient_id=patient_id,
            history_result=history_result,
            image_result=image_result,
            drug_result=drug_result,
            clinical_result=clinical_result,
            research_result=research_result
        )
        
        # Calculate overall analysis confidence
        aggregated_results['overall_confidence'] = _calculate_overall_confidence(
            history_result, image_result, drug_result, clinical_result, research_result
        )
        
        # Generate unified clinical summary
        aggregated_results['clinical_summary'] = _generate_unified_summary(
            history_result, image_result, drug_result, clinical_result, research_result
        )
        
        # Add priority flags and recommendations
        aggregated_results['priority_flags'] = _identify_priority_flags(
            image_result, drug_result
        )
        
        aggregated_results['recommendations'] = _generate_unified_recommendations(
            history_result, image_result, drug_result, clinical_result, research_result
        )
        
        logger.info(f"[Orchestrator] Comprehensive analysis {analysis_id} completed successfully")
        
        return aggregated_results
        
    except Exception as e:
        logger.error(f"[Orchestrator] Fatal error in analysis {analysis_id}: {str(e)}")
        return {
            'analysis_id': analysis_id,
            'patient_id': patient_id,
            'status': 'failed',
            'error': str(e),
            'completed_at': datetime.utcnow().isoformat()
        }


@celery_app.task(bind=True, name='agents.orchestrator.image_only_analysis')
def orchestrate_image_only_analysis(
    self,
    analysis_id: str,
    patient_id: str,
    image_s3_path: str,
    patient_context: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Quick image analysis workflow (skip other agents)
    """
    logger.info(f"[Orchestrator] Starting image-only analysis {analysis_id}")
    
    try:
        image_result = analyze_medical_image.apply_async(
            kwargs={
                'image_s3_path': image_s3_path,
                'patient_context': patient_context or {},
                'analysis_id': analysis_id
            }
        ).get(timeout=120)
        
        return {
            'analysis_id': analysis_id,
            'patient_id': patient_id,
            'status': 'completed',
            'analysis_type': 'image_only',
            'image_analysis': image_result,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"[Orchestrator] Image analysis failed: {str(e)}")
        return {
            'analysis_id': analysis_id,
            'status': 'failed',
            'error': str(e)
        }


@celery_app.task(bind=True, name='agents.orchestrator.drug_safety_analysis')
def orchestrate_drug_safety_analysis(
    self,
    analysis_id: str,
    patient_id: str,
    medications: List[str],
    conditions: List[str] = None,
    allergies: List[str] = None,
    age: int = None
) -> Dict[str, Any]:
    """
    Quick drug safety check workflow
    """
    logger.info(f"[Orchestrator] Starting drug safety analysis {analysis_id}")
    
    try:
        drug_result = analyze_drug_safety.apply_async(
            kwargs={
                'medications': medications,
                'patient_conditions': conditions or [],
                'allergies': allergies or [],
                'age': age,
                'analysis_id': analysis_id
            }
        ).get(timeout=60)
        
        return {
            'analysis_id': analysis_id,
            'patient_id': patient_id,
            'status': 'completed',
            'analysis_type': 'drug_safety_only',
            'drug_safety': drug_result,
            'completed_at': datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"[Orchestrator] Drug safety analysis failed: {str(e)}")
        return {
            'analysis_id': analysis_id,
            'status': 'failed',
            'error': str(e)
        }


# Helper Functions

def save_agent_data(agent_name: str, data: Dict[str, Any], patient_id: str):
    """Save agent data to JSON file in Agent data folder"""
    try:
        base_path = Path(__file__).parent / "Agent data"
        agent_folder_map = {
            "history": "History Agent",
            "image": "Image Agent",
            "drug": "Drug Agent",
            "clinical": "Clinical Agent",
            "research": "Research Agent"
        }
        
        folder_name = agent_folder_map.get(agent_name)
        if not folder_name:
            return
            
        folder_path = base_path / folder_name
        folder_path.mkdir(parents=True, exist_ok=True)
        
        filename = f"{patient_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        file_path = folder_path / filename
        
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
            
    except Exception as e:
        logger.error(f"Failed to save agent data for {agent_name}: {e}")


def _should_run_research_agent(image_result: Dict, drug_result: Dict) -> bool:
    """
    Determine if research agent should run based on findings severity
    """
    # Run research if image shows significant findings
    if image_result:
        confidence = image_result.get('confidence', 0)
        findings = image_result.get('findings', [])
        if confidence > 0.7 and len(findings) > 0:
            return True
    
    # Run research if drug issues are severe
    if drug_result:
        severity = drug_result.get('severity', 'none')
        if severity in ['critical', 'major']:
            return True
    
    return False


def _extract_clinical_findings(
    image_result: Dict,
    drug_result: Dict,
    history_result: Dict
) -> List[str]:
    """
    Extract key clinical findings for research query
    """
    findings = []
    
    # Image findings
    if image_result:
        findings.extend(image_result.get('findings', []))
    
    # Drug interaction issues
    if drug_result:
        interactions = drug_result.get('interactions', [])
        for interaction in interactions:
            findings.append(f"{interaction['description']}")
    
    # Significant conditions from history
    if history_result:
        conditions = history_result.get('demographics', {}).get('medical_conditions', [])
        findings.extend(conditions[:3])  # Top 3 conditions
    
    return findings[:10]  # Limit to 10 findings


def _aggregate_agent_results(
    analysis_id: str,
    patient_id: str,
    history_result: Dict,
    image_result: Optional[Dict],
    drug_result: Optional[Dict],
    research_result: Optional[Dict],
    clinical_result: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    Aggregate results from all agents into unified structure
    """
    return {
        'analysis_id': analysis_id,
        'patient_id': patient_id,
        'status': 'completed',
        'analysis_type': 'comprehensive',
        'timestamp': datetime.utcnow().isoformat(),
        
        # Individual agent results
        'patient_history': history_result,
        'image_analysis': image_result,
        'drug_safety': drug_result,
        'research_evidence': research_result,
        'clinical_decision': clinical_result,
        
        # Metadata
        'agents_executed': [
            'history',
            'image' if image_result else None,
            'drug' if drug_result else None,
            'research' if research_result else None,
            'clinical' if clinical_result else None
        ],
        'execution_metadata': {
            'total_agents': sum([1, 1 if image_result else 0, 1 if drug_result else 0, 1 if research_result else 0, 1 if clinical_result else 0]),
            'successful_agents': sum([
                1 if history_result.get('status') == 'completed' else 0,
                1 if image_result and image_result.get('status') == 'completed' else 0,
                1 if drug_result and drug_result.get('status') == 'completed' else 0,
                1 if research_result and research_result.get('status') == 'completed' else 0,
                1 if clinical_result and clinical_result.get('status') == 'completed' else 0
            ])
        }
    }


def _calculate_overall_confidence(
    history_result: Dict,
    image_result: Optional[Dict],
    drug_result: Optional[Dict],
    research_result: Optional[Dict],
    clinical_result: Optional[Dict] = None
) -> float:
    """
    Calculate weighted overall confidence score
    """
    confidences = []
    weights = []
    
    # History confidence (weight: 1.0)
    if history_result:
        confidences.append(history_result.get('confidence', 0.5))
        weights.append(1.0)
    
    # Image confidence (weight: 1.5 - most important)
    if image_result:
        confidences.append(image_result.get('confidence', 0.5))
        weights.append(1.5)
    
    # Drug confidence (weight: 1.2)
    if drug_result:
        confidences.append(drug_result.get('confidence', 0.5))
        weights.append(1.2)
    
    # Research confidence (weight: 0.8)
    if research_result:
        confidences.append(research_result.get('confidence', 0.5))
        weights.append(0.8)

    # Clinical confidence (weight: 1.3)
    if clinical_result:
        confidences.append(0.85) # Mock confidence for clinical
        weights.append(1.3)
    
    if not confidences:
        return 0.5
    
    weighted_sum = sum(c * w for c, w in zip(confidences, weights))
    total_weight = sum(weights)
    
    return round(weighted_sum / total_weight, 2)


def _generate_unified_summary(
    history_result: Dict,
    image_result: Optional[Dict],
    drug_result: Optional[Dict],
    research_result: Optional[Dict],
    clinical_result: Optional[Dict] = None
) -> str:
    """
    Generate unified clinical summary from all agents
    """
    summary_parts = []
    
    # Patient context
    if history_result:
        demographics = history_result.get('demographics', {})
        age = demographics.get('age')
        gender = demographics.get('gender')
        conditions = demographics.get('medical_conditions', [])
        
        summary_parts.append(
            f"Patient is a {age}-year-old {gender} with history of {', '.join(conditions[:3])}."
        )
    
    # Image findings
    if image_result:
        findings = image_result.get('findings', [])
        if findings:
            summary_parts.append(f"Imaging reveals {', '.join(findings)}.")
    
    # Drug concerns
    if drug_result:
        severity = drug_result.get('severity', 'none')
        if severity in ['critical', 'major']:
            interaction_count = len(drug_result.get('interactions', []))
            summary_parts.append(
                f"Medication review identified {interaction_count} {severity}-severity drug interaction(s)."
            )
    
    # Clinical insights
    if clinical_result:
        risk = clinical_result.get('risk_stratification', {}).get('risk_level', 'Unknown')
        summary_parts.append(f"Clinical risk stratification indicates {risk} risk.")

    # Research support
    if research_result:
        evidence_count = len(research_result.get('evidence', []))
        if evidence_count > 0:
            summary_parts.append(
                f"Clinical findings supported by {evidence_count} evidence-based sources."
            )
    
    return " ".join(summary_parts)


def _identify_priority_flags(
    image_result: Optional[Dict],
    drug_result: Optional[Dict],
    clinical_result: Optional[Dict] = None
) -> List[Dict[str, Any]]:
    """
    Identify critical issues requiring immediate attention
    """
    flags = []
    
    # Critical image findings
    if image_result:
        confidence = image_result.get('confidence', 0)
        findings = image_result.get('findings', [])
        
        critical_keywords = ['mass', 'tumor', 'hemorrhage', 'fracture', 'pneumothorax']
        for finding in findings:
            if any(keyword in finding.lower() for keyword in critical_keywords):
                flags.append({
                    'type': 'critical_finding',
                    'source': 'image_analysis',
                    'severity': 'critical',
                    'description': finding,
                    'action_required': 'Immediate clinical review recommended'
                })
    
    # Critical drug interactions
    if drug_result:
        severity = drug_result.get('severity', 'none')
        if severity == 'critical':
            interactions = drug_result.get('interactions', [])
            for interaction in interactions:
                if interaction.get('severity') == 'critical':
                    flags.append({
                        'type': 'drug_interaction',
                        'source': 'drug_safety',
                        'severity': 'critical',
                        'description': interaction.get('description', ''),
                        'action_required': 'Consider medication adjustment'
                    })
    
    # High clinical risk
    if clinical_result:
        risk = clinical_result.get('risk_stratification', {}).get('risk_level')
        if risk == 'High':
            flags.append({
                'type': 'clinical_risk',
                'source': 'clinical_decision',
                'severity': 'major',
                'description': 'High clinical risk score',
                'action_required': 'Close monitoring required'
            })
    
    return flags


def _generate_unified_recommendations(
    history_result: Dict,
    image_result: Optional[Dict],
    drug_result: Optional[Dict],
    research_result: Optional[Dict],
    clinical_result: Optional[Dict] = None
) -> List[str]:
    """
    Generate unified clinical recommendations
    """
    recommendations = []
    
    # Image-based recommendations
    if image_result:
        findings = image_result.get('findings', [])
        if findings:
            recommendations.append(
                "Follow-up imaging recommended to monitor identified findings"
            )
    
    # Drug-based recommendations
    if drug_result:
        severity = drug_result.get('severity', 'none')
        if severity in ['critical', 'major']:
            recommendations.extend(drug_result.get('recommendations', []))
    
    # Clinical recommendations
    if clinical_result:
        recommendations.extend(clinical_result.get('recommendations', []))

    # Research-based recommendations
    if research_result:
        research_recs = research_result.get('recommendations', [])
        recommendations.extend(research_recs)
    
    # History-based recommendations
    if history_result:
        risk_factors = history_result.get('risk_factors', [])
        if 'diabetes' in str(risk_factors).lower():
            recommendations.append("Continue routine diabetes monitoring and glycemic control")
        if 'hypertension' in str(risk_factors).lower():
            recommendations.append("Regular blood pressure monitoring recommended")
    
    # Remove duplicates while preserving order
    seen = set()
    unique_recommendations = []
    for rec in recommendations:
        if rec not in seen:
            seen.add(rec)
            unique_recommendations.append(rec)
    
    return unique_recommendations[:10]  # Top 10 recommendations


# Export for Celery task discovery
__all__ = [
    'orchestrate_comprehensive_analysis',
    'orchestrate_image_only_analysis',
    'orchestrate_drug_safety_analysis'
]
