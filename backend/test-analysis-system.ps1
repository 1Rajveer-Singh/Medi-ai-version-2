# Test Multi-Agent Analysis System
# Quick integration test script

Write-Host "🧪 Multi-Agent Analysis System - Integration Tests" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

$API_BASE = "http://localhost:8000"
$API_MULTI_AGENT = "$API_BASE/api/v1/multi-agent"

# Function to make HTTP requests
function Invoke-APITest {
    param(
        [string]$Method = "GET",
        [string]$Endpoint,
        [object]$Body = $null,
        [string]$Description
    )
    
    Write-Host "▶ Testing: $Description" -ForegroundColor Yellow
    Write-Host "  $Method $Endpoint" -ForegroundColor Gray
    
    try {
        if ($Body) {
            $response = Invoke-RestMethod -Uri "$API_MULTI_AGENT$Endpoint" -Method $Method -Body ($Body | ConvertTo-Json) -ContentType "application/json" -ErrorAction Stop
        } else {
            $response = Invoke-RestMethod -Uri "$API_MULTI_AGENT$Endpoint" -Method $Method -ErrorAction Stop
        }
        
        Write-Host "  ✅ Success" -ForegroundColor Green
        return $response
    } catch {
        Write-Host "  ❌ Failed: $($_.Exception.Message)" -ForegroundColor Red
        return $null
    }
    Write-Host ""
}

# Test 1: Health Check
Write-Host "Test 1: System Health Check" -ForegroundColor Cyan
Write-Host "-" * 70
$health = Invoke-APITest -Endpoint "/health" -Description "Health endpoint"
if ($health) {
    Write-Host "  Status: $($health.status)" -ForegroundColor Green
}
Write-Host ""

# Test 2: Demo Comprehensive Analysis
Write-Host "Test 2: Demo Comprehensive Analysis" -ForegroundColor Cyan
Write-Host "-" * 70
$comprehensiveJob = Invoke-APITest -Method "POST" -Endpoint "/demo/comprehensive" -Description "Submit comprehensive analysis"
if ($comprehensiveJob) {
    $analysisId = $comprehensiveJob.analysis_id
    Write-Host "  Analysis ID: $analysisId" -ForegroundColor Green
    Write-Host "  Status: $($comprehensiveJob.status)" -ForegroundColor Green
    Write-Host "  Estimated Time: $($comprehensiveJob.estimated_time_seconds) seconds" -ForegroundColor Green
    
    # Poll for completion
    Write-Host ""
    Write-Host "  ⏳ Waiting for analysis to complete..." -ForegroundColor Yellow
    
    $completed = $false
    $maxWait = 30  # 30 attempts
    $attempt = 0
    
    while (-not $completed -and $attempt -lt $maxWait) {
        Start-Sleep -Seconds 2
        $attempt++
        
        $status = Invoke-RestMethod -Uri "$API_MULTI_AGENT/analysis/$analysisId/status" -ErrorAction SilentlyContinue
        
        if ($status.status -eq "SUCCESS") {
            Write-Host "  ✅ Analysis completed successfully!" -ForegroundColor Green
            Write-Host ""
            Write-Host "  Results Summary:" -ForegroundColor Cyan
            Write-Host "  - Overall Confidence: $($status.result.overall_confidence)" -ForegroundColor Gray
            Write-Host "  - Agents Executed: $($status.result.execution_metadata.successful_agents)" -ForegroundColor Gray
            Write-Host "  - Clinical Summary: $($status.result.clinical_summary)" -ForegroundColor Gray
            $completed = $true
        } elseif ($status.status -eq "FAILURE") {
            Write-Host "  ❌ Analysis failed: $($status.error)" -ForegroundColor Red
            $completed = $true
        } elseif ($status.status -eq "PROGRESS") {
            $progress = $status.progress
            Write-Host "  Progress: $($progress.current)% - $($progress.status)" -ForegroundColor Yellow
        }
    }
    
    if (-not $completed) {
        Write-Host "  ⚠️  Timeout waiting for analysis" -ForegroundColor Yellow
    }
}
Write-Host ""

# Test 3: Demo Image Analysis
Write-Host "Test 3: Demo Image Analysis Only" -ForegroundColor Cyan
Write-Host "-" * 70
$imageJob = Invoke-APITest -Method "POST" -Endpoint "/demo/imaging" -Description "Submit image analysis"
if ($imageJob) {
    Write-Host "  Analysis ID: $($imageJob.analysis_id)" -ForegroundColor Green
    Write-Host "  Estimated Time: $($imageJob.estimated_time_seconds) seconds" -ForegroundColor Green
}
Write-Host ""

# Test 4: Demo Drug Safety Check
Write-Host "Test 4: Demo Drug Safety Analysis" -ForegroundColor Cyan
Write-Host "-" * 70
$drugJob = Invoke-APITest -Method "POST" -Endpoint "/demo/drug-safety" -Description "Submit drug safety check"
if ($drugJob) {
    Write-Host "  Analysis ID: $($drugJob.analysis_id)" -ForegroundColor Green
    Write-Host "  Estimated Time: $($drugJob.estimated_time_seconds) seconds" -ForegroundColor Green
}
Write-Host ""

# Test 5: Custom Comprehensive Analysis
Write-Host "Test 5: Custom Comprehensive Analysis Request" -ForegroundColor Cyan
Write-Host "-" * 70
$customRequest = @{
    patient_id = "TEST_PATIENT_001"
    image_s3_path = "s3://medical-images/test/chest-xray.dcm"
    medications = @("Metformin", "Lisinopril", "Atorvastatin")
    conditions = @("Type 2 Diabetes", "Hypertension")
    metadata = @{
        test = $true
        source = "integration_test"
    }
}
$customJob = Invoke-APITest -Method "POST" -Endpoint "/analysis/comprehensive" -Body $customRequest -Description "Custom comprehensive analysis"
if ($customJob) {
    Write-Host "  Analysis ID: $($customJob.analysis_id)" -ForegroundColor Green
}
Write-Host ""

# Summary
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "🎉 Test Suite Completed" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "  1. Check Celery worker logs for task execution details" -ForegroundColor Gray
Write-Host "  2. View API docs: http://localhost:8000/api/v1/docs" -ForegroundColor Gray
Write-Host "  3. Monitor Redis: redis-cli KEYS '*'" -ForegroundColor Gray
Write-Host "  4. Test from frontend AnalyzePage.jsx" -ForegroundColor Gray
Write-Host ""
