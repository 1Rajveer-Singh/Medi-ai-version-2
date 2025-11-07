"""
Agent Report database model for AI agent results
"""
from sqlalchemy import Column, String, Integer, DateTime, Text, Enum, ForeignKey, DECIMAL
from database_types import JSONBCompat, ARRAYCompat, INETCompat
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class AgentType(str, enum.Enum):
    """AI Agent type enumeration"""
    IMAGING_ANALYSIS = "imaging_analysis"
    CLINICAL_DECISION = "clinical_decision"
    DRUG_INTERACTION = "drug_interaction"
    HISTORY_SYNTHESIS = "history_synthesis"
    PRECISION_MEDICINE = "precision_medicine"
    RESEARCH = "research"


class AgentStatus(str, enum.Enum):
    """Agent execution status enumeration"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


class AgentReport(Base):
    """
    Agent Report model for storing individual AI agent results
    """
    __tablename__ = "agent_reports"

    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Unique Report Identifier
    report_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Foreign Keys
    analysis_job_id = Column(Integer, ForeignKey('analysis_jobs.id', ondelete='CASCADE'), nullable=False, index=True)
    diagnosis_id = Column(Integer, ForeignKey('diagnoses.id', ondelete='SET NULL'), index=True)
    
    # Agent Information
    agent_type = Column(Enum(AgentType), nullable=False, index=True)
    agent_name = Column(String(100), nullable=False)
    agent_version = Column(String(50))
    
    # Execution Status
    status = Column(Enum(AgentStatus), default=AgentStatus.PENDING, nullable=False, index=True)
    
    # Input Data
    input_data = Column(JSONBCompat)
    
    # Results
    findings = Column(JSONBCompat)  # Array of findings
    recommendations = Column(JSONBCompat)  # Array of recommendations
    confidence_score = Column(DECIMAL(5, 2))
    
    # Detailed Analysis
    summary = Column(Text)
    detailed_report = Column(Text)
    key_insights = Column(JSONBCompat)  # Array of key insights
    
    # Imaging Agent Specific
    detected_abnormalities = Column(JSONBCompat)  # Array of detected abnormalities
    segmentation_results = Column(JSONBCompat)  # Segmentation masks/coordinates
    roi_analysis = Column(JSONBCompat)  # Region of interest analysis
    
    # Clinical Decision Agent Specific
    diagnosis_suggestions = Column(JSONBCompat)  # Array of diagnosis suggestions
    treatment_options = Column(JSONBCompat)  # Array of treatment options
    risk_factors = Column(JSONBCompat)  # Array of identified risk factors
    clinical_guidelines = Column(JSONBCompat)  # Relevant clinical guidelines
    
    # Drug Interaction Agent Specific
    drug_interactions = Column(JSONBCompat)  # Array of drug interactions
    contraindications = Column(JSONBCompat)  # Array of contraindications
    dosage_recommendations = Column(JSONBCompat)  # Dosage recommendations
    alternative_medications = Column(JSONBCompat)  # Alternative medication suggestions
    
    # History Synthesis Agent Specific
    timeline_events = Column(JSONBCompat)  # Array of timeline events
    medical_history_summary = Column(Text)
    trend_analysis = Column(JSONBCompat)  # Trend analysis results
    
    # Precision Medicine Agent Specific
    genetic_markers = Column(JSONBCompat)  # Array of genetic markers
    personalized_recommendations = Column(JSONBCompat)  # Personalized recommendations
    biomarker_analysis = Column(JSONBCompat)  # Biomarker analysis
    
    # Research Agent Specific
    relevant_studies = Column(JSONBCompat)  # Array of relevant research papers
    evidence_level = Column(String(50))
    clinical_trials = Column(JSONBCompat)  # Array of relevant clinical trials
    
    # Quality Metrics
    accuracy = Column(DECIMAL(5, 2))
    precision_score = Column(DECIMAL(5, 2))
    recall_score = Column(DECIMAL(5, 2))
    f1_score = Column(DECIMAL(5, 2))
    
    # Execution Details
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)
    error_message = Column(Text)
    warnings = Column(JSONBCompat)  # Array of warnings
    
    # Model Information
    model_name = Column(String(200))
    model_version = Column(String(50))
    model_parameters = Column(JSONBCompat)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    # analysis_job = relationship("AnalysisJob", back_populates="agent_reports")
    # diagnosis = relationship("Diagnosis", back_populates="agent_reports")
    
    def __repr__(self):
        return f"<AgentReport(id={self.id}, agent='{self.agent_type}', status='{self.status}')>"
