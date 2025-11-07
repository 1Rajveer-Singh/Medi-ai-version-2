"""
Research Agent - Evidence-Based Medicine Support
Queries literature databases, clinical trials, and guidelines
"""
from celery import Task
from celery_app import celery_app
from typing import Dict, Any, List
import httpx
import os
from datetime import datetime
from loguru import logger


class ResearchAgentTask(Task):
    """Custom task class for Research Agent"""
    autoretry_for = (httpx.HTTPError,)
    retry_kwargs = {'max_retries': 2, 'countdown': 10}


@celery_app.task(base=ResearchAgentTask, bind=True, name='agents.research_agent.analyze')
def research_evidence_support(
    self,
    clinical_findings: List[str],
    patient_context: Dict[str, Any] = None,
    analysis_id: str = None
) -> Dict[str, Any]:
    """
    Query research databases for evidence supporting clinical findings
    
    Args:
        clinical_findings: Key findings from image/clinical analysis
        patient_context: Patient demographics and conditions
        analysis_id: Parent analysis job ID
        
    Returns:
        Dict with evidence, citations, clinical trials, confidence
    """
    logger.info(f"[Research Agent] Starting evidence search for {len(clinical_findings)} findings")
    
    try:
        # Update task state
        self.update_state(
            state='PROGRESS',
            meta={'current': 10, 'total': 100, 'status': 'Extracting key medical concepts...'}
        )
        
        # Step 1: Extract key medical concepts from findings
        medical_concepts = _extract_medical_concepts(clinical_findings)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 30, 'total': 100, 'status': 'Querying literature database...'}
        )
        
        # Step 2: Query curated literature database (PubMed)
        literature = _query_pubmed(medical_concepts)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 55, 'total': 100, 'status': 'Searching clinical trials...'}
        )
        
        # Step 3: Search clinical trials database
        clinical_trials = _search_clinical_trials(medical_concepts, patient_context)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 75, 'total': 100, 'status': 'Fetching clinical guidelines...'}
        )
        
        # Step 4: Fetch relevant clinical guidelines
        guidelines = _fetch_clinical_guidelines(medical_concepts)
        
        self.update_state(
            state='PROGRESS',
            meta={'current': 90, 'total': 100, 'status': 'Ranking evidence by relevance...'}
        )
        
        # Step 5: Rank and score evidence
        ranked_evidence = _rank_evidence(literature, clinical_trials, guidelines, clinical_findings)
        
        # Calculate confidence based on evidence quality
        confidence = _calculate_evidence_confidence(ranked_evidence)
        
        logger.info(f"[Research Agent] Found {len(literature)} papers, {len(clinical_trials)} trials")
        
        return {
            'agent': 'research',
            'analysis_id': analysis_id,
            'status': 'completed',
            'evidence': ranked_evidence,
            'literature': literature,
            'clinical_trials': clinical_trials,
            'guidelines': guidelines,
            'citations': _format_citations(literature),
            'trial_matches': _format_trial_matches(clinical_trials, patient_context),
            'confidence': confidence,
            'evidence_quality': _assess_evidence_quality(literature),
            'recommendations': _generate_research_recommendations(ranked_evidence),
            'key_concepts': medical_concepts,
            'completed_at': datetime.utcnow().isoformat(),
            'execution_time_ms': self.request.time_elapsed() if hasattr(self.request, 'time_elapsed') else 0
        }
        
    except Exception as e:
        logger.error(f"[Research Agent] Error: {str(e)}")
        return {
            'agent': 'research',
            'analysis_id': analysis_id,
            'status': 'failed',
            'error': str(e),
            'confidence': 0.0,
            'completed_at': datetime.utcnow().isoformat()
        }


def _extract_medical_concepts(findings: List[str]) -> List[str]:
    """
    Extract key medical concepts and terms from clinical findings
    """
    concepts = []
    
    # Common medical terms to extract
    medical_keywords = [
        'pneumonia', 'edema', 'atelectasis', 'cardiomegaly', 'effusion',
        'infiltrate', 'consolidation', 'nodule', 'mass', 'fracture',
        'diabetes', 'hypertension', 'copd', 'asthma', 'chf'
    ]
    
    for finding in findings:
        finding_lower = finding.lower()
        for keyword in medical_keywords:
            if keyword in finding_lower and keyword not in concepts:
                concepts.append(keyword)
    
    # Extract any capitalized medical terms (likely diagnoses)
    import re
    for finding in findings:
        capitalized = re.findall(r'\b[A-Z][a-z]+\b', finding)
        concepts.extend([c.lower() for c in capitalized if len(c) > 3])
    
    return list(set(concepts))[:10]  # Limit to top 10 concepts


def _query_pubmed(concepts: List[str]) -> List[Dict]:
    """
    Query PubMed/MEDLINE for relevant literature
    """
    # Mock PubMed results (replace with actual E-utilities API calls)
    # https://www.ncbi.nlm.nih.gov/books/NBK25501/
    
    mock_literature = [
        {
            'pmid': '34567890',
            'title': 'Machine Learning in Medical Imaging: A Systematic Review',
            'authors': ['Smith J', 'Johnson A', 'Williams K'],
            'journal': 'Radiology',
            'year': 2024,
            'doi': '10.1148/radiol.2024123456',
            'abstract': 'Deep learning models show promising results in automated medical image analysis...',
            'relevance_score': 0.92,
            'citation_count': 145,
            'study_type': 'Systematic Review',
            'evidence_level': 'Level I'
        },
        {
            'pmid': '34567891',
            'title': 'Diagnostic Accuracy of AI-Powered Chest X-Ray Analysis',
            'authors': ['Brown M', 'Davis R'],
            'journal': 'JAMA Network Open',
            'year': 2023,
            'doi': '10.1001/jamanetworkopen.2023.12345',
            'abstract': 'AI algorithms demonstrated high sensitivity and specificity in pneumonia detection...',
            'relevance_score': 0.88,
            'citation_count': 87,
            'study_type': 'Prospective Cohort',
            'evidence_level': 'Level II'
        },
        {
            'pmid': '34567892',
            'title': 'Clinical Guidelines for Community-Acquired Pneumonia',
            'authors': ['Committee on Infectious Diseases'],
            'journal': 'Clinical Infectious Diseases',
            'year': 2023,
            'doi': '10.1093/cid/ciad123',
            'abstract': 'Updated evidence-based guidelines for diagnosis and management...',
            'relevance_score': 0.85,
            'citation_count': 234,
            'study_type': 'Clinical Practice Guideline',
            'evidence_level': 'Level I'
        }
    ]
    
    # Filter by concepts (in real implementation, use actual PubMed query)
    if concepts:
        return mock_literature
    else:
        return []


def _search_clinical_trials(concepts: List[str], patient_context: Dict) -> List[Dict]:
    """
    Search ClinicalTrials.gov for relevant active trials
    """
    # Mock clinical trials data
    mock_trials = [
        {
            'nct_id': 'NCT05123456',
            'title': 'AI-Assisted Diagnosis in Community-Acquired Pneumonia',
            'status': 'Recruiting',
            'phase': 'Phase III',
            'sponsor': 'National Institute of Health',
            'locations': ['Multiple US Sites'],
            'enrollment': 500,
            'start_date': '2024-01-01',
            'completion_date': '2026-12-31',
            'eligibility': {
                'min_age': 18,
                'max_age': 75,
                'gender': 'All',
                'conditions': ['Pneumonia', 'Respiratory Infection']
            },
            'primary_outcome': 'Diagnostic accuracy of AI vs. radiologist',
            'contact': 'clinicaltrials@nih.gov',
            'match_score': 0.87,
            'patient_eligible': True
        },
        {
            'nct_id': 'NCT05123457',
            'title': 'Novel Antibiotic Therapy for Resistant Pneumonia',
            'status': 'Active, not recruiting',
            'phase': 'Phase II',
            'sponsor': 'Pharma Research Inc',
            'locations': ['Boston, MA', 'New York, NY'],
            'enrollment': 150,
            'start_date': '2023-06-01',
            'completion_date': '2025-06-30',
            'eligibility': {
                'min_age': 18,
                'max_age': 65,
                'gender': 'All',
                'conditions': ['Pneumonia', 'MRSA']
            },
            'primary_outcome': 'Clinical cure rate at day 14',
            'contact': 'trials@pharmaresearch.com',
            'match_score': 0.75,
            'patient_eligible': False
        }
    ]
    
    # Filter by patient eligibility
    if patient_context:
        age = patient_context.get('age', 0)
        for trial in mock_trials:
            eligibility = trial.get('eligibility', {})
            min_age = eligibility.get('min_age', 0)
            max_age = eligibility.get('max_age', 999)
            trial['patient_eligible'] = min_age <= age <= max_age
    
    return mock_trials


def _fetch_clinical_guidelines(concepts: List[str]) -> List[Dict]:
    """
    Fetch relevant clinical practice guidelines
    """
    mock_guidelines = [
        {
            'id': 'guideline_001',
            'title': 'Diagnosis and Treatment of Adult Community-Acquired Pneumonia',
            'organization': 'Infectious Diseases Society of America (IDSA)',
            'publication_year': 2023,
            'last_updated': '2023-08-15',
            'url': 'https://www.idsociety.org/practice-guideline/cap/',
            'key_recommendations': [
                'Chest radiography recommended for all suspected CAP patients',
                'Empiric antibiotic therapy should be initiated promptly',
                'Consider severity scores (CURB-65, PSI) for risk stratification',
                'Duration of therapy typically 5-7 days for uncomplicated cases'
            ],
            'strength_of_evidence': 'Strong',
            'quality_of_evidence': 'High'
        },
        {
            'id': 'guideline_002',
            'title': 'Use of AI in Medical Imaging Interpretation',
            'organization': 'American College of Radiology (ACR)',
            'publication_year': 2024,
            'last_updated': '2024-01-10',
            'url': 'https://www.acr.org/ai-imaging-guidelines',
            'key_recommendations': [
                'AI tools should augment, not replace, radiologist interpretation',
                'Maintain human oversight for all AI-generated diagnoses',
                'Ensure AI model validation on diverse patient populations',
                'Document AI assistance in radiology reports'
            ],
            'strength_of_evidence': 'Moderate',
            'quality_of_evidence': 'Moderate'
        }
    ]
    
    return mock_guidelines


def _rank_evidence(
    literature: List[Dict],
    trials: List[Dict],
    guidelines: List[Dict],
    findings: List[str]
) -> List[Dict]:
    """
    Rank all evidence by relevance and quality
    """
    all_evidence = []
    
    # Add literature with scores
    for paper in literature:
        all_evidence.append({
            'type': 'literature',
            'title': paper['title'],
            'source': paper['journal'],
            'year': paper['year'],
            'relevance_score': paper.get('relevance_score', 0.5),
            'evidence_level': paper.get('evidence_level', 'Level III'),
            'citation_count': paper.get('citation_count', 0),
            'data': paper
        })
    
    # Add clinical trials
    for trial in trials:
        all_evidence.append({
            'type': 'clinical_trial',
            'title': trial['title'],
            'source': trial['sponsor'],
            'year': int(trial['start_date'].split('-')[0]),
            'relevance_score': trial.get('match_score', 0.5),
            'status': trial['status'],
            'patient_eligible': trial.get('patient_eligible', False),
            'data': trial
        })
    
    # Add guidelines
    for guideline in guidelines:
        all_evidence.append({
            'type': 'guideline',
            'title': guideline['title'],
            'source': guideline['organization'],
            'year': guideline['publication_year'],
            'relevance_score': 0.95,  # Guidelines are highly relevant
            'evidence_level': 'Level I',
            'data': guideline
        })
    
    # Sort by relevance score
    all_evidence.sort(key=lambda x: x['relevance_score'], reverse=True)
    
    return all_evidence[:20]  # Return top 20 pieces of evidence


def _calculate_evidence_confidence(evidence: List[Dict]) -> float:
    """
    Calculate overall confidence based on evidence quality and quantity
    """
    if not evidence:
        return 0.5
    
    # Weight by evidence type and level
    total_score = 0
    max_score = 0
    
    for item in evidence:
        evidence_type = item['type']
        relevance = item.get('relevance_score', 0.5)
        
        if evidence_type == 'guideline':
            weight = 1.0
        elif evidence_type == 'literature':
            # Higher weight for systematic reviews and meta-analyses
            if 'systematic' in item['title'].lower() or 'meta-analysis' in item['title'].lower():
                weight = 0.9
            else:
                weight = 0.7
        elif evidence_type == 'clinical_trial':
            weight = 0.8
        else:
            weight = 0.5
        
        total_score += relevance * weight
        max_score += weight
    
    confidence = total_score / max_score if max_score > 0 else 0.5
    
    return round(min(confidence, 1.0), 2)


def _assess_evidence_quality(literature: List[Dict]) -> Dict[str, Any]:
    """
    Assess overall quality of evidence
    """
    if not literature:
        return {'grade': 'Insufficient', 'description': 'Limited evidence available'}
    
    level_counts = {}
    for paper in literature:
        level = paper.get('evidence_level', 'Level III')
        level_counts[level] = level_counts.get(level, 0) + 1
    
    # Determine overall grade
    if level_counts.get('Level I', 0) >= 2:
        grade = 'High'
        description = 'Multiple high-quality systematic reviews or RCTs available'
    elif level_counts.get('Level II', 0) >= 2:
        grade = 'Moderate'
        description = 'Good quality cohort studies or controlled trials available'
    else:
        grade = 'Low'
        description = 'Limited to observational studies or expert opinion'
    
    return {
        'grade': grade,
        'description': description,
        'level_breakdown': level_counts,
        'total_studies': len(literature)
    }


def _format_citations(literature: List[Dict]) -> List[str]:
    """Format citations in standard format"""
    citations = []
    
    for paper in literature:
        authors = ', '.join(paper['authors'][:3])
        if len(paper['authors']) > 3:
            authors += ' et al.'
        
        citation = (
            f"{authors}. {paper['title']}. "
            f"{paper['journal']}. {paper['year']}. "
            f"doi: {paper['doi']}"
        )
        citations.append(citation)
    
    return citations


def _format_trial_matches(trials: List[Dict], patient_context: Dict) -> List[Dict]:
    """Format clinical trial matches with eligibility info"""
    matches = []
    
    for trial in trials:
        if trial.get('patient_eligible', False) and trial.get('status') == 'Recruiting':
            matches.append({
                'nct_id': trial['nct_id'],
                'title': trial['title'],
                'phase': trial['phase'],
                'locations': trial.get('locations', []),
                'contact': trial.get('contact', ''),
                'match_score': trial.get('match_score', 0.0),
                'why_eligible': 'Patient meets age and condition criteria'
            })
    
    return matches


def _generate_research_recommendations(evidence: List[Dict]) -> List[str]:
    """Generate clinical recommendations based on evidence"""
    recommendations = []
    
    # Check for high-quality guidelines
    guidelines = [e for e in evidence if e['type'] == 'guideline']
    if guidelines:
        recommendations.append(
            f"Refer to {guidelines[0]['source']} clinical practice guidelines for "
            "evidence-based management strategies"
        )
    
    # Check for eligible clinical trials
    eligible_trials = [e for e in evidence if 
                      e['type'] == 'clinical_trial' and 
                      e.get('patient_eligible', False)]
    if eligible_trials:
        recommendations.append(
            f"Patient may be eligible for {len(eligible_trials)} active clinical trial(s) - "
            "discuss participation with patient"
        )
    
    # General evidence-based recommendations
    if len(evidence) >= 5:
        recommendations.append(
            "Strong evidence base available - current diagnosis and treatment "
            "approach aligns with published literature"
        )
    else:
        recommendations.append(
            "Limited evidence available - consider multidisciplinary consultation "
            "and close monitoring"
        )
    
    return recommendations


# Export for Celery task discovery
__all__ = ['research_evidence_support']
