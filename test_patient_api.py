"""
Test patient API endpoints
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_create_patient():
    """Test creating a new patient"""
    payload = {
        "mrn": "MRN-2025-000124",
        "basic_information": {
            "first_name": "Jane",
            "last_name": "Smith",
            "date_of_birth": "1985-08-20",
            "gender": "Female",
            "profile_photo_url": ""
        },
        "contact_information": {
            "phone": "+1234567890",
            "email": "jane.smith@example.com",
            "address_line1": "456 Oak Avenue",
            "city": "Boston",
            "state": "MA",
            "zip_code": "02101",
            "country": "USA"
        },
        "identity_documents": {
            "aadhaar_number": "987654321012",
            "pan_number": "XYZAB9876C"
        },
        "emergency_contact": {
            "name": "John Smith",
            "phone": "+0987654321",
            "relationship": "Spouse"
        },
        "insurance_information": {
            "provider": "UnitedHealth",
            "policy_number": "UH789012"
        },
        "previous_hospital_information": {
            "hospital_name": "City Hospital",
            "city": "Cambridge",
            "state": "MA",
            "previous_mrn": "CH-2020-555"
        },
        "consent_information": {
            "ai_assist_consent": True,
            "treatment_consent": True,
            "data_sharing_consent": True,
            "research_consent": True
        }
    }
    
    print("🔹 Testing CREATE patient...")
    try:
        # The backend expects multipart/form-data with 'patient_data' as a JSON string
        files = {
            'patient_data': (None, json.dumps(payload), 'application/json'),
        }
        # If we had a photo, we would add it here:
        # 'photo': ('photo.jpg', open('photo.jpg', 'rb'), 'image/jpeg')
        
        response = requests.post(f"{BASE_URL}/patients", files=files)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 201:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            return response.json()
        else:
            print(f"Error Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_get_patients():
    """Test getting list of patients"""
    print("\n🔹 Testing GET patients...")
    try:
        response = requests.get(f"{BASE_URL}/patients?page=1&limit=10")
        print(f"Status Code: {response.status_code}")
        if response.status_code != 200:
             print(f"Error Response: {response.text}")
             return None
        data = response.json()
        print(f"Total patients: {data.get('total', 0)}")
        print(f"Patients returned: {len(data.get('patients', []))}")
        return data
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_generate_mrn():
    """Test MRN generation"""
    print("\n🔹 Testing GENERATE MRN...")
    try:
        response = requests.post(f"{BASE_URL}/patients/generate-mrn")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.json()
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("=" * 60)
    print("Patient API Test Suite")
    print("=" * 60)
    
    # Test 1: Generate MRN
    mrn_result = test_generate_mrn()
    
    # Test 2: Create patient
    create_result = test_create_patient()
    
    # Test 3: Get patients list
    list_result = test_get_patients()
    
    print("\n" + "=" * 60)
    print("✅ Test suite completed!")
    print("=" * 60)
