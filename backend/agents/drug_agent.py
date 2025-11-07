"""
Drug Agent - Medication Safety and Interaction Analysis
Checks drug-drug interactions, contraindications, dosage safety
"""
from celery import Task
from celery_app import celery_app
from typing import Dict, Any, List
import httpx
import os
from datetime import datetime
from loguru import logger


class DrugAgentTask(Task):
    """Custom task class for Drug Agent"""
    autoretry_for = (httpx.HTTPError,)
    retry_kwargs = {'max_retries': 2, 'countdown': 5}


@celery_app.task(base=DrugAgentTask, bind=True, name='agents.drug_agent.analyze')
def analyze_drug_safety(
    self,
    medications: List[Dict[str, Any]],
    patient_data: Dict[str, Any] = None,
    analysis_id: str = None
) -> Dict[str, Any]:
    """
    Analyze drug safety, interactions, and contraindications
    
    Args:
        medications: List of medications with names, dosages
        patient_data: Patient demographics and conditions
        analysis_id: Parent analysis job ID
        
    Returns:
        Dict with drug flags, severity levels, recommendations
    """
    logger.info(f"[Drug Agent] Starting drug safety analysis for {len(medications)} medications")
    
    try:
        # Update task state
        self.update_state(
            state='PROGRESS',
            meta={'current': 10, 'total': 100, 'status': 'Fetching medication list...'}
        )
        
        # Step 1: Normalize medication names
        normalized_meds = _normalize_medication_names(medications)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 30, 'total': 100, 'status': 'Querying interaction database...'}
        )
        
        # Step 2: Query drug interaction database
        interactions = _query_drug_interactions(normalized_meds)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 60, 'total': 100, 'status': 'Checking contraindications...'}
        )
        
        # Step 3: Check contraindications based on patient conditions
        contraindications = _check_contraindications(normalized_meds, patient_data)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 80, 'total': 100, 'status': 'Calculating risk severity...'}
        )
        
        # Step 4: Calculate overall risk severity
        severity = _calculate_risk_severity(interactions, contraindications)
        
        # Step 5: Generate recommendations
        recommendations = _generate_drug_recommendations(
            interactions, contraindications, severity, medications
        )
        
        logger.info(f"[Drug Agent] Completed. Found {len(interactions)} interactions, severity: {severity}")
        
        return {
            'agent': 'drug',
            'analysis_id': analysis_id,
            'status': 'completed',
            'medications_analyzed': len(medications),
            'drug_flags': _format_drug_flags(interactions, contraindications),
            'interactions': interactions,
            'contraindications': contraindications,
            'severity': severity,
            'severity_score': _severity_to_score(severity),
            'recommendations': recommendations,
            'critical_alerts': _extract_critical_alerts(interactions, contraindications),
            'dosage_adjustments': _check_dosage_adjustments(medications, patient_data),
            'monitoring_requirements': _determine_monitoring_requirements(medications),
            'completed_at': datetime.utcnow().isoformat(),
            'execution_time_ms': self.request.time_elapsed() if hasattr(self.request, 'time_elapsed') else 0
        }
        
    except Exception as e:
        logger.error(f"[Drug Agent] Error: {str(e)}")
        return {
            'agent': 'drug',
            'analysis_id': analysis_id,
            'status': 'failed',
            'error': str(e),
            'severity': 'unknown',
            'completed_at': datetime.utcnow().isoformat()
        }


def _normalize_medication_names(medications: List[Dict]) -> List[Dict]:
    """
    Normalize medication names to generic/standard format
    """
    normalized = []
    
    for med in medications:
        # Extract medication name (handle various formats)
        name = med.get('name') or med.get('medication') or med.get('drug_name', '')
        
        # Remove dosage info from name if present
        name_clean = name.split()[0] if name else 'Unknown'
        
        normalized.append({
            'original_name': med.get('name', ''),
            'generic_name': name_clean.lower(),
            'dosage': med.get('dosage', ''),
            'frequency': med.get('frequency', ''),
            'route': med.get('route', 'oral'),
            'rxcui': None  # RxNorm Concept Unique Identifier (would be fetched from RxNav)
        })
    
    return normalized


def _query_drug_interactions(medications: List[Dict]) -> List[Dict]:
    """
    Query RxNav or drug interaction database
    """
    interactions = []
    
    # Mock drug interaction data (replace with actual RxNav API calls)
    # Example: https://rxnav.nlm.nih.gov/REST/interaction/list.json
    
    # Check for known dangerous combinations
    drug_names = [med['generic_name'] for med in medications]
    
    # Common interaction patterns (mock data)
    if 'metformin' in drug_names and 'contrast' in str(drug_names):
        interactions.append({
            'drug1': 'metformin',
            'drug2': 'iodinated contrast',
            'severity': 'major',
            'description': 'Risk of lactic acidosis with contrast-induced nephropathy',
            'clinical_effects': 'Increased risk of acute kidney injury',
            'management': 'Hold metformin 48 hours before and after contrast administration',
            'references': ['FDA Drug Safety Communication', 'UpToDate']
        })
    
    if 'warfarin' in drug_names and ('aspirin' in drug_names or 'nsaid' in str(drug_names)):
        interactions.append({
            'drug1': 'warfarin',
            'drug2': 'aspirin/NSAID',
            'severity': 'major',
            'description': 'Increased bleeding risk',
            'clinical_effects': 'Significantly increased risk of GI bleeding',
            'management': 'Consider alternative anticoagulation strategy or gastroprotection',
            'references': ['CHEST Guidelines']
        })
    
    if 'lisinopril' in drug_names and 'potassium' in str(drug_names):
        interactions.append({
            'drug1': 'lisinopril',
            'drug2': 'potassium supplement',
            'severity': 'moderate',
            'description': 'Risk of hyperkalemia',
            'clinical_effects': 'Elevated serum potassium levels',
            'management': 'Monitor potassium levels regularly',
            'references': ['American Heart Association Guidelines']
        })
    
    # Simulated additional interactions
    if len(medications) >= 3:
        interactions.append({
            'drug1': medications[0]['generic_name'],
            'drug2': medications[1]['generic_name'],
            'severity': 'minor',
            'description': 'Minor pharmacokinetic interaction',
            'clinical_effects': 'Minimal clinical significance',
            'management': 'No action required, monitor patient response',
            'references': ['Micromedex']
        })
    
    return interactions


def _check_contraindications(medications: List[Dict], patient_data: Dict) -> List[Dict]:
    """
    Check for contraindications based on patient conditions
    """
    if not patient_data:
        return []
    
    contraindications = []
    conditions = patient_data.get('chronic_conditions', [])
    allergies = patient_data.get('allergies', [])
    
    for med in medications:
        drug_name = med['generic_name']
        
        # Check allergies
        for allergy in allergies:
            if allergy.lower() in drug_name or drug_name in allergy.lower():
                contraindications.append({
                    'medication': med['original_name'],
                    'type': 'allergy',
                    'severity': 'critical',
                    'reason': f'Patient has documented allergy to {allergy}',
                    'action': 'DISCONTINUE IMMEDIATELY - Find alternative medication'
                })
        
        # Check condition-based contraindications
        if 'kidney' in str(conditions).lower() or 'renal' in str(conditions).lower():
            if drug_name in ['metformin', 'nsaid', 'gabapentin']:
                contraindications.append({
                    'medication': med['original_name'],
                    'type': 'condition',
                    'severity': 'major',
                    'reason': f'{med["original_name"]} requires dose adjustment in renal impairment',
                    'action': 'Adjust dose based on GFR or consider alternative'
                })
        
        if 'liver' in str(conditions).lower() or 'hepatic' in str(conditions).lower():
            if drug_name in ['acetaminophen', 'statins']:
                contraindications.append({
                    'medication': med['original_name'],
                    'type': 'condition',
                    'severity': 'major',
                    'reason': f'Hepatotoxicity risk with {med["original_name"]}',
                    'action': 'Monitor liver function tests regularly or use alternative'
                })
    
    return contraindications


def _calculate_risk_severity(interactions: List[Dict], contraindications: List[Dict]) -> str:
    """
    Calculate overall risk severity
    """
    severity_scores = {
        'critical': 4,
        'major': 3,
        'moderate': 2,
        'minor': 1
    }
    
    max_interaction_score = max(
        [severity_scores.get(i.get('severity', 'minor'), 1) for i in interactions],
        default=0
    )
    
    max_contraindication_score = max(
        [severity_scores.get(c.get('severity', 'minor'), 1) for c in contraindications],
        default=0
    )
    
    max_score = max(max_interaction_score, max_contraindication_score)
    
    if max_score >= 4:
        return 'critical'
    elif max_score >= 3:
        return 'major'
    elif max_score >= 2:
        return 'moderate'
    else:
        return 'minor'


def _severity_to_score(severity: str) -> int:
    """Convert severity level to numeric score"""
    mapping = {
        'critical': 4,
        'major': 3,
        'moderate': 2,
        'minor': 1,
        'unknown': 0
    }
    return mapping.get(severity.lower(), 0)


def _generate_drug_recommendations(
    interactions: List[Dict],
    contraindications: List[Dict],
    severity: str,
    medications: List[Dict]
) -> List[str]:
    """
    Generate clinical recommendations based on findings
    """
    recommendations = []
    
    # Critical recommendations first
    for contra in contraindications:
        if contra['severity'] == 'critical':
            recommendations.append(f"🚨 CRITICAL: {contra['action']}")
    
    # Major interactions
    major_interactions = [i for i in interactions if i.get('severity') == 'major']
    if major_interactions:
        recommendations.append(
            f"Review {len(major_interactions)} major drug interaction(s) - "
            "consultation with pharmacy recommended"
        )
    
    # General recommendations
    if severity in ['critical', 'major']:
        recommendations.append("Consider medication reconciliation with clinical pharmacist")
        recommendations.append("Obtain baseline labs before continuing current regimen")
    
    if len(medications) >= 5:
        recommendations.append(
            "Patient on polypharmacy (5+ medications) - "
            "assess for deprescribing opportunities"
        )
    
    # Monitoring recommendations
    recommendations.append("Monitor for signs of adverse drug reactions")
    recommendations.append("Schedule follow-up in 2-4 weeks to assess medication efficacy")
    
    if not recommendations:
        recommendations.append("No significant drug safety concerns identified")
        recommendations.append("Continue current medication regimen as prescribed")
    
    return recommendations


def _format_drug_flags(interactions: List[Dict], contraindications: List[Dict]) -> List[Dict]:
    """
    Format drug flags for frontend display
    """
    flags = []
    
    for interaction in interactions:
        flags.append({
            'type': 'interaction',
            'severity': interaction['severity'],
            'title': f"{interaction['drug1']} + {interaction['drug2']}",
            'description': interaction['description'],
            'action': interaction.get('management', 'Monitor patient')
        })
    
    for contra in contraindications:
        flags.append({
            'type': 'contraindication',
            'severity': contra['severity'],
            'title': f"{contra['medication']} - {contra['type'].title()} Alert",
            'description': contra['reason'],
            'action': contra['action']
        })
    
    # Sort by severity
    severity_order = {'critical': 0, 'major': 1, 'moderate': 2, 'minor': 3}
    flags.sort(key=lambda x: severity_order.get(x['severity'], 4))
    
    return flags


def _extract_critical_alerts(interactions: List[Dict], contraindications: List[Dict]) -> List[str]:
    """Extract critical alerts requiring immediate attention"""
    alerts = []
    
    critical_interactions = [i for i in interactions if i.get('severity') == 'critical']
    for ci in critical_interactions:
        alerts.append(f"CRITICAL INTERACTION: {ci['drug1']} + {ci['drug2']} - {ci['description']}")
    
    critical_contras = [c for c in contraindications if c.get('severity') == 'critical']
    for cc in critical_contras:
        alerts.append(f"CONTRAINDICATION: {cc['medication']} - {cc['reason']}")
    
    return alerts


def _check_dosage_adjustments(medications: List[Dict], patient_data: Dict) -> List[Dict]:
    """
    Check if dosage adjustments are needed
    """
    adjustments = []
    
    if not patient_data:
        return adjustments
    
    age = patient_data.get('age', 0)
    
    # Age-based adjustments
    if age >= 65:
        for med in medications:
            if med.get('name', '').lower() in ['benzodiazepines', 'anticholinergics']:
                adjustments.append({
                    'medication': med.get('name', ''),
                    'reason': 'Elderly patient (age ≥65)',
                    'recommendation': 'Consider dose reduction or alternative therapy',
                    'beers_criteria': True
                })
    
    return adjustments


def _determine_monitoring_requirements(medications: List[Dict]) -> List[Dict]:
    """
    Determine lab monitoring requirements
    """
    monitoring = []
    
    drug_names = [med.get('generic_name', '').lower() for med in medications]
    
    if 'warfarin' in drug_names:
        monitoring.append({
            'test': 'INR/PT',
            'frequency': 'Weekly initially, then monthly when stable',
            'reason': 'Warfarin therapy monitoring'
        })
    
    if any(statin in drug_names for statin in ['atorvastatin', 'simvastatin', 'rosuvastatin']):
        monitoring.append({
            'test': 'Lipid panel, LFTs',
            'frequency': '6-12 weeks after initiation, then annually',
            'reason': 'Statin efficacy and hepatotoxicity monitoring'
        })
    
    if 'metformin' in drug_names:
        monitoring.append({
            'test': 'HbA1c, Creatinine, B12',
            'frequency': 'HbA1c every 3 months, Cr annually, B12 if symptomatic',
            'reason': 'Diabetes control and renal function monitoring'
        })
    
    return monitoring


# Export for Celery task discovery
__all__ = ['analyze_drug_safety']
