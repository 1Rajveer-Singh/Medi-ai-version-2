# Quick Test Script for Meadi-AI Backend API
# Tests all patient management endpoints

Write-Host "🧪 Testing Meadi-AI Backend API" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

$baseUrl = "http://localhost:8000/api/v1"

# Test 1: Health Check
Write-Host "1️⃣  Testing Health Check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "✅ Health Check: $($health.status)" -ForegroundColor Green
    Write-Host "   Service: $($health.service) v$($health.version)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Health Check Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Test 2: Generate MRN
Write-Host "2️⃣  Testing MRN Generation..." -ForegroundColor Yellow
try {
    $mrnResponse = Invoke-RestMethod -Uri "$baseUrl/patients/generate-mrn" -Method Post
    $generatedMRN = $mrnResponse.mrn
    Write-Host "✅ Generated MRN: $generatedMRN" -ForegroundColor Green
} catch {
    Write-Host "❌ MRN Generation Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Test 3: Create Patient
Write-Host "3️⃣  Testing Create Patient..." -ForegroundColor Yellow
$patientData = @{
    mrn = $generatedMRN
    basic_information = @{
        first_name = "John"
        last_name = "Doe"
        date_of_birth = "1990-01-15"
        blood_type = "O+"
        allergies = "Penicillin"
    }
    contact_information = @{
        email = "john.doe@example.com"
        phone = "+1234567890"
        address = "123 Main St"
        city = "New York"
        state = "NY"
        zip_code = "10001"
        country = "USA"
    }
    emergency_contact = @{
        name = "Jane Doe"
        relationship = "Spouse"
        phone = "+1234567891"
        email = "jane.doe@example.com"
    }
    consent_information = @{
        treatment_consent = $true
        data_sharing_consent = $true
        research_consent = $false
    }
} | ConvertTo-Json -Depth 10

try {
    $patient = Invoke-RestMethod -Uri "$baseUrl/patients" -Method Post -Body $patientData -ContentType "application/json"
    $patientId = $patient.id
    Write-Host "✅ Patient Created: ID=$patientId, MRN=$($patient.mrn)" -ForegroundColor Green
    Write-Host "   Name: $($patient.basic_information.first_name) $($patient.basic_information.last_name)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Create Patient Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Test 4: Get Patients (Pagination)
Write-Host "4️⃣  Testing Get Patients (Paginated)..." -ForegroundColor Yellow
try {
    $patients = Invoke-RestMethod -Uri "$baseUrl/patients?page=1&limit=10&filter=all" -Method Get
    Write-Host "✅ Retrieved Patients: $($patients.total) total, Page $($patients.page)/$($patients.total_pages)" -ForegroundColor Green
    Write-Host "   Showing $($patients.patients.Count) records" -ForegroundColor Gray
} catch {
    Write-Host "❌ Get Patients Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Test 5: Get Single Patient
Write-Host "5️⃣  Testing Get Single Patient..." -ForegroundColor Yellow
try {
    $singlePatient = Invoke-RestMethod -Uri "$baseUrl/patients/$patientId" -Method Get
    Write-Host "✅ Retrieved Patient: $($singlePatient.mrn)" -ForegroundColor Green
    Write-Host "   Email: $($singlePatient.contact_information.email)" -ForegroundColor Gray
} catch {
    Write-Host "❌ Get Single Patient Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Test 6: Update Patient
Write-Host "6️⃣  Testing Update Patient..." -ForegroundColor Yellow
$updateData = @{
    basic_information = @{
        first_name = "John"
        last_name = "Doe"
        date_of_birth = "1990-01-15"
        blood_type = "AB+"
        allergies = "Penicillin, Sulfa drugs"
    }
} | ConvertTo-Json -Depth 10

try {
    $updated = Invoke-RestMethod -Uri "$baseUrl/patients/$patientId" -Method Put -Body $updateData -ContentType "application/json"
    Write-Host "✅ Patient Updated: Blood Type changed to $($updated.basic_information.blood_type)" -ForegroundColor Green
} catch {
    Write-Host "❌ Update Patient Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Test 7: Search Patients
Write-Host "7️⃣  Testing Search Patients..." -ForegroundColor Yellow
try {
    $searchResults = Invoke-RestMethod -Uri "$baseUrl/patients/search/?q=john&page=1&limit=10" -Method Get
    Write-Host "✅ Search Results: Found $($searchResults.total) patients matching 'john'" -ForegroundColor Green
} catch {
    Write-Host "❌ Search Patients Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Test 8: Delete Patient (Soft Delete)
Write-Host "8️⃣  Testing Delete Patient..." -ForegroundColor Yellow
try {
    $deleteResult = Invoke-RestMethod -Uri "$baseUrl/patients/$patientId" -Method Delete
    Write-Host "✅ Patient Archived: $($deleteResult.message)" -ForegroundColor Green
} catch {
    Write-Host "❌ Delete Patient Failed: $_" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Summary
Write-Host "================================" -ForegroundColor Cyan
Write-Host "🎉 All Tests Passed Successfully!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Test Summary:" -ForegroundColor White
Write-Host "  ✅ Health Check" -ForegroundColor Gray
Write-Host "  ✅ MRN Generation" -ForegroundColor Gray
Write-Host "  ✅ Create Patient" -ForegroundColor Gray
Write-Host "  ✅ Get Patients (Pagination)" -ForegroundColor Gray
Write-Host "  ✅ Get Single Patient" -ForegroundColor Gray
Write-Host "  ✅ Update Patient" -ForegroundColor Gray
Write-Host "  ✅ Search Patients" -ForegroundColor Gray
Write-Host "  ✅ Delete Patient (Soft Delete)" -ForegroundColor Gray
