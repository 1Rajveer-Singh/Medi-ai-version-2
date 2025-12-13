"""Compatibility layer exposing the enhanced patient model under the legacy import path."""
from .patient_enhanced import (  # noqa: F401
    Patient,
    PatientStatus,
    Gender,
    ConsentMethod,
    BloodType,
)

__all__ = [
    "Patient",
    "PatientStatus",
    "Gender",
    "ConsentMethod",
    "BloodType",
]
