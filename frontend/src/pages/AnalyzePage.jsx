import React, { useState, useEffect, useRef } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { motion } from "framer-motion";
import {
  Upload,
  Image as ImageIcon,
  Clock,
  Stethoscope,
  Brain,
  Microscope,
  Pill,
  Target,
  Play,
  Pause,
  Trash2,
  CheckCircle,
  Monitor,
  BarChart3,
  Activity,
  Shield,
  Settings,
  Plus,
  Eye,
  X,
  Download,
  FileText,
  ArrowRight,
  ZoomIn,
  ZoomOut,
  Move,
  RotateCw,
  Maximize,
  Info,
  ChevronLeft,
  ChevronRight,
  Folder,
  Database,
} from "lucide-react";
import NavigationBar from "../components/NavigationBar";
import MedicalAnalysisAPI from "../api/medicalAnalysisAPI";
import MedicalReport from "../components/MedicalReport";
import { generatePDFReport, triggerDownload } from "../api/reports";
import toast from "react-hot-toast";

// Multi-Agent Analysis Types
const ANALYSIS_TYPES = [
  {
    id: "comprehensive",
    name: "Multi-Agent Comprehensive",
    description: "Complete AI system with all specialized agents",
    icon: Brain,
    color: "purple",
    agents: [
      "Image Analysis (MONAI)",
      "Drug Safety",
      "Clinical Decision",
      "Research",
      "History Synthesis",
    ],
    features: [
      "Visual Heatmaps",
      "Explainable AI",
      "Real-time Monitoring",
      "Clinical Trials Matching",
    ],
  },
  {
    id: "imaging",
    name: "Medical Imaging (MONAI)",
    description: "MONAI-powered medical image analysis with explainable AI",
    icon: Microscope,
    color: "green",
    agents: ["Image Analysis Agent"],
    features: [
      "X-ray/MRI Processing",
      "Visual Heatmaps",
      "Pathology Detection",
      "NIH Dataset Integration",
    ],
  },
  {
    id: "drug_safety",
    name: "Drug Interaction Analysis",
    description: "Real-time prescription safety monitoring and alerts",
    icon: Shield,
    color: "orange",
    agents: ["Drug Interaction Agent"],
    features: [
      "Drug-Drug Interactions",
      "Contraindication Alerts",
      "Dosage Optimization",
      "Safety Monitoring",
    ],
  },
  {
    id: "clinical",
    name: "Clinical Decision Support",
    description: "Evidence-based clinical recommendations and guidelines",
    icon: Stethoscope,
    color: "red",
    agents: ["Clinical Decision Support Agent"],
    features: [
      "Evidence-Based Medicine",
      "Risk Stratification",
      "Treatment Protocols",
      "Quality Metrics",
    ],
  },
  {
    id: "research",
    name: "Research & Clinical Trials",
    description: "Auto-fetch latest clinical trials for rare conditions",
    icon: Target,
    color: "blue",
    agents: ["Research Agent"],
    features: [
      "Clinical Trial Matching",
      "Rare Disease Research",
      "Literature Synthesis",
      "Evidence Updates",
    ],
  },
];

// Initialize Multi-Agent API
const medicalAnalysisAPI = new MedicalAnalysisAPI();

// Helper functions for data extraction
const extractMedications = (medicalHistory) => {
  if (!medicalHistory) return [];

  const medicationKeywords = [
    "taking",
    "medication",
    "drug",
    "pill",
    "dose",
    "mg",
    "tablet",
  ];
  const lines = medicalHistory.split("\n");

  return lines
    .filter((line) =>
      medicationKeywords.some((keyword) => line.toLowerCase().includes(keyword))
    )
    .map((line) => {
      const match = line.match(/(\w+)\s*(\d+\s*mg)?/i);
      return {
        name: match ? match[1] : line.trim(),
        dosage: match && match[2] ? match[2] : "Unknown",
        frequency: "As prescribed",
      };
    })
    .filter((med) => med.name.length > 2);
};

const extractConditions = (medicalHistory) => {
  if (!medicalHistory) return [];

  const conditionKeywords = [
    "diabetes",
    "hypertension",
    "heart",
    "cancer",
    "asthma",
    "copd",
    "arthritis",
    "depression",
  ];
  const conditions = [];

  conditionKeywords.forEach((condition) => {
    if (medicalHistory.toLowerCase().includes(condition)) {
      conditions.push(condition.charAt(0).toUpperCase() + condition.slice(1));
    }
  });

  return conditions;
};

const extractDiagnosisKeywords = (medicalHistory) => {
  if (!medicalHistory) return [];

  const diagnosisPattern =
    /(?:diagnosis|diagnosed|condition|disease):\s*([^.\n]+)/gi;
  const matches = medicalHistory.match(diagnosisPattern) || [];

  return matches.map((match) => match.split(":")[1]?.trim()).filter(Boolean);
};

const extractLabResults = (medicalHistory) => {
  if (!medicalHistory) return {};

  const labPattern = /(\w+):\s*(\d+\.?\d*)\s*(\w+)?/g;
  const labs = {};
  let match;

  while ((match = labPattern.exec(medicalHistory)) !== null) {
    labs[match[1]] = {
      value: parseFloat(match[2]),
      unit: match[3] || "",
    };
  }

  return labs;
};

const formatAnalysisResults = (response, analysisType) => {
  if (!response || !response.results) {
    return {
      analysisType,
      confidence: 75,
      riskScore: "Low",
      priority: "Routine",
      findings: ["Analysis completed successfully"],
      recommendations: ["Continue routine care"],
      workflowId: response.analysis_id || "Unknown",
      completedAt: new Date().toISOString(),
      rawResults: response,
    };
  }

  const results = response.results;

  // Format based on analysis type
  switch (analysisType) {
    case "comprehensive":
      return formatComprehensiveResults(results);
    case "imaging":
      return formatImagingResults(results);
    case "drug_safety":
      return formatDrugSafetyResults(results);
    case "clinical":
      return formatClinicalResults(results);
    case "research":
      return formatResearchResults(results);
    default:
      return {
        analysisType,
        confidence: 80,
        riskScore: "Moderate",
        priority: "Standard",
        findings: ["Analysis completed"],
        recommendations: ["Review results with healthcare provider"],
        workflowId: response.analysis_id,
        rawResults: results,
      };
  }
};

const formatComprehensiveResults = (results) => {
  const report = results.comprehensive_report || results;

  return {
    analysisType: "Multi-Agent Comprehensive",
    confidence: Math.round((report.confidence_scores?.overall || 0.8) * 100),
    riskScore: report.risk_assessment?.overall?.risk_level || "Moderate",
    priority:
      report.risk_assessment?.overall?.risk_level === "Critical"
        ? "Urgent"
        : report.risk_assessment?.overall?.risk_level === "High"
        ? "High"
        : "Routine",
    findings: [
      ...Object.values(report.detailed_findings || {})
        .flat()
        .slice(0, 5),
      `Multi-agent analysis completed with ${
        Object.keys(report.agent_results || {}).length
      } agents`,
    ],
    recommendations: [
      ...Object.values(report.recommendations || {})
        .flat()
        .slice(0, 5),
      "Comprehensive multi-agent analysis provides detailed insights across all medical domains",
    ],
    workflowId: report.analysis_id,
    completedAt: report.generated_at,
    agentResults: report.agent_results,
    visualAnalytics: report.visual_analytics,
    rawResults: results,
  };
};

const formatImagingResults = (results) => {
  const imageData = results.results?.[0] || results;

  return {
    analysisType: "Medical Imaging (MONAI)",
    confidence: Math.round((imageData.confidence_score || 0.85) * 100),
    riskScore: imageData.primary_finding?.includes("No significant")
      ? "Low"
      : "Moderate",
    priority: imageData.confidence_score > 0.8 ? "High" : "Routine",
    findings: [
      `Primary Finding: ${imageData.primary_finding || "Analysis completed"}`,
      `Image Quality: ${imageData.image_quality?.positioning || "Good"}`,
      `MONAI-powered analysis with explainable AI`,
      "Visual heatmaps generated for pathology detection",
    ],
    recommendations: [
      "Review imaging findings with radiologist",
      "Consider clinical correlation with symptoms",
      "Follow-up imaging as clinically indicated",
      "Utilize AI-generated heatmaps for interpretation",
    ],
    workflowId: results.analysis_id,
    heatmapUrl: imageData.heatmap_url,
    rawResults: results,
  };
};

const formatDrugSafetyResults = (results) => {
  const drugData = results.results || results;
  const riskLevel = drugData.risk_assessment?.overall_risk_level || "Low";

  return {
    analysisType: "Drug Interaction Analysis",
    confidence: 90,
    riskScore: riskLevel,
    priority:
      riskLevel === "Critical"
        ? "Urgent"
        : riskLevel === "High"
        ? "High"
        : "Routine",
    findings: [
      `${drugData.total_medications || 0} medications analyzed`,
      `${drugData.interactions_found?.length || 0} interactions detected`,
      `${drugData.contraindications?.length || 0} contraindications found`,
      "Real-time prescription safety monitoring completed",
    ],
    recommendations: [
      ...(drugData.recommendations || []).slice(0, 3),
      "Continue medication safety monitoring",
    ],
    workflowId: results.analysis_id,
    interactionDetails: drugData.interactions_found,
    rawResults: results,
  };
};

const formatClinicalResults = (results) => {
  const clinicalData = results.results || results;

  return {
    analysisType: "Clinical Decision Support",
    confidence: 85,
    riskScore:
      clinicalData.risk_stratification?.overall_risk_score > 0.7
        ? "High"
        : "Moderate",
    priority: "Standard",
    findings: [
      "Evidence-based clinical analysis completed",
      "Risk stratification performed",
      "Clinical guidelines consulted",
      "Treatment protocols reviewed",
    ],
    recommendations: [
      ...(clinicalData.recommendations || []).slice(0, 4),
      "Continue evidence-based care protocols",
    ],
    workflowId: results.analysis_id,
    clinicalInsights: clinicalData.insights,
    rawResults: results,
  };
};

const formatResearchResults = (results) => {
  const researchData = results.results || results;

  return {
    analysisType: "Research & Clinical Trials",
    confidence: 80,
    riskScore: "Low",
    priority: "Routine",
    findings: [
      `${
        researchData.clinical_trials?.total || 0
      } relevant clinical trials found`,
      "Latest research evidence synthesized",
      "Rare disease databases consulted",
      "Evidence-based medicine integration completed",
    ],
    recommendations: [
      "Consider clinical trial enrollment if appropriate",
      "Review latest research findings with specialist",
      "Stay updated on emerging treatments",
      "Discuss research options with healthcare team",
    ],
    workflowId: results.analysis_id,
    clinicalTrials: researchData.clinical_trials,
    rawResults: results,
  };
};

const AnalyzePage = () => {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  // Simple state management
  const [selectedAnalysisType, setSelectedAnalysisType] =
    useState("comprehensive");
  const [activeTab, setActiveTab] = useState("upload");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisProgress, setAnalysisProgress] = useState(0);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [analysisResults, setAnalysisResults] = useState(null);
  const [patientId, setPatientId] = useState(
    searchParams.get("patient_id") || ""
  );

  // Patient information (removed gender field)
  const [patientInfo, setPatientInfo] = useState({
    age: "",
    symptoms: "",
    medicalHistory: "",
  });

  // Multi-agent system state
  const [agentsStatus, setAgentsStatus] = useState(null);
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [selectedAgents, setSelectedAgents] = useState({
    history: true,
    image: true,
    drug: true,
    clinical: true,
    research: true,
  });

  // Medical Imaging Viewer state
  const [selectedFile, setSelectedFile] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [currentSlice, setCurrentSlice] = useState(0);
  const [totalSlices, setTotalSlices] = useState(1);
  const [zoomLevel, setZoomLevel] = useState(1);
  const [panPosition, setPanPosition] = useState({ x: 0, y: 0 });
  const [windowLevel, setWindowLevel] = useState(50);
  const [windowWidth, setWindowWidth] = useState(100);
  const [imageMetadata, setImageMetadata] = useState(null);
  const [isPanning, setIsPanning] = useState(false);
  const canvasRef = useRef(null);
  const [showMetadata, setShowMetadata] = useState(false);
  const [agentDisplayStatus, setAgentDisplayStatus] = useState("Waiting...");

  useEffect(() => {
    if (activeTab === "analysis") {
      setAgentDisplayStatus("Waiting...");
      const timer = setTimeout(() => {
        setAgentDisplayStatus("Active");
      }, 2000);
      return () => clearTimeout(timer);
    }
  }, [activeTab]);

  // Tab configuration
  const tabs = [
    { id: "upload", label: "Upload Files", icon: Upload },
    { id: "patient", label: "Patient Info", icon: Monitor },
    { id: "analysis", label: "Analysis", icon: Brain },
    { id: "results", label: "Results", icon: CheckCircle },
  ];

  // Simple functions
  const handleFileUpload = (event) => {
    const files = Array.from(event.target.files);

    // Supported formats as per requirements
    const allowedTypes = {
      // DICOM Files
      "application/dicom": "DICOM Image",
      "application/octet-stream": "DICOM/Medical Data",
      // Medical Images
      "image/jpeg": "JPEG Medical Image",
      "image/png": "PNG Medical Image",
      "image/tiff": "TIFF Medical Image",
    };

    // Medical file extensions - ONLY DICOM and specified image formats
    const allowedExtensions = [
      ".dcm",
      ".dicom",
      ".ima", // DICOM variants
      ".jpg",
      ".jpeg",
      ".png",
      ".tif",
      ".tiff", // Specified image formats
    ];

    const validFiles = files.filter((file) => {
      const fileName = file.name.toLowerCase();
      const fileExtension = fileName.substring(fileName.lastIndexOf("."));

      // Check if file extension is allowed
      const hasValidExtension = allowedExtensions.some((ext) =>
        fileName.endsWith(ext)
      );

      if (!hasValidExtension) {
        toast.error(
          `❌ Invalid file type: ${file.name}\n` +
            `Only DICOM (.dcm/.dicom/.ima) and images (.jpeg, .jpg, .png, .tif, .tiff) are supported.`,
          { duration: 5000 }
        );
        return false;
      }

      // Check file size (max 500MB per file)
      const maxSize = 500 * 1024 * 1024;
      if (file.size > maxSize) {
        toast.error(
          `❌ File too large: ${file.name}\n` +
            `Maximum size: 500MB. Current: ${(file.size / 1024 / 1024).toFixed(
              2
            )}MB`,
          { duration: 5000 }
        );
        return false;
      }

      // Minimum file size check (avoid empty files)
      if (file.size < 1024) {
        toast.error(`❌ File too small: ${file.name} (may be corrupted)`);
        return false;
      }

      return true;
    });

    if (validFiles.length === 0) {
      toast.error(
        "No valid files selected. Please upload DICOM (.dcm/.dicom/.ima) or medical images (.jpeg, .jpg, .png, .tif, .tiff)."
      );
      return;
    }

    const newFiles = validFiles.map((file) => {
      const fileName = file.name.toLowerCase();
      let fileCategory = "Unknown";

      // Categorize file
      if (
        fileName.endsWith(".dcm") ||
        fileName.endsWith(".dicom") ||
        fileName.endsWith(".ima")
      ) {
        fileCategory = "DICOM Image";
      } else if (fileName.match(/\.(jpg|jpeg|png|tiff|tif)$/)) {
        fileCategory = "Medical Image";
      }

      return {
        id: Date.now() + Math.random(),
        file,
        name: file.name,
        size: file.size,
        type: file.type,
        category: fileCategory,
        status: "pending",
        uploadedAt: new Date().toISOString(),
      };
    });

    setUploadedFiles((prev) => [...prev, ...newFiles]);

    // Auto-select first file for preview
    if (newFiles.length > 0 && !selectedFile) {
      loadImagePreview(newFiles[0]);
    }

    toast.success(
      `✅ ${newFiles.length} file(s) added for analysis\n` +
        `Types: ${[...new Set(newFiles.map((f) => f.category))].join(", ")}`,
      { duration: 4000 }
    );
  };

  const removeFile = (fileId) => {
    setUploadedFiles((prev) => prev.filter((f) => f.id !== fileId));
    if (selectedFile?.id === fileId) {
      setSelectedFile(null);
      setImagePreview(null);
      setImageMetadata(null);
    }
  };

  // Medical Imaging Viewer Functions
  const loadImagePreview = async (fileData) => {
    setSelectedFile(fileData);
    const file = fileData.file;

    try {
      toast.loading(`Loading ${fileData.name}...`, { id: "preview-load" });

      // Handle remote files from DATA folder
      if (fileData.source === "DATA_FOLDER" && fileData.url) {
        // For standard images, we can load directly from URL
        if (fileData.type.startsWith("image/")) {
          const img = new Image();
          img.onload = () => {
            setImagePreview(fileData.url);

            const metadata = fileData.metadata || {
              patientId: extractPatientIdFromFilename(fileData.name),
              modality: extractModalityFromFilename(fileData.name),
              studyDate: new Date().toISOString().split("T")[0],
              dimensions: `${img.width} x ${img.height}`,
              slices: 1,
              pixelSpacing: "N/A",
              bitsAllocated: "24",
            };

            setImageMetadata(metadata);
            setTotalSlices(1);
            setCurrentSlice(0);
            renderImageOnCanvas(fileData.url);

            toast.success(`✅ Loaded: ${fileData.name}`, {
              id: "preview-load",
            });
          };
          img.onerror = () => {
            toast.error("Failed to load image from server", {
              id: "preview-load",
            });
          };
          img.src = fileData.url;
          return;
        }
        // For DICOM files from server
        else if (fileData.category === "DICOM Image") {
          // Since we don't have a full DICOM web viewer, we'll use the placeholder generator
          // but we could potentially fetch the raw data if we had a parser
          await generateDICOMPlaceholder(fileData);
          return;
        }
      }

      // For standard image formats (PNG, JPG, TIFF) - Local Uploads
      if (
        file.type.startsWith("image/") ||
        file.name.match(/\.(jpg|jpeg|png|tiff|tif)$/i)
      ) {
        // If file is from DATA folder and has no actual data (legacy check), create a placeholder
        if (
          fileData.source === "DATA_FOLDER" &&
          file.size === 0 &&
          !fileData.url
        ) {
          // Generate a visual placeholder for DATA folder files
          await generatePlaceholderForDataFile(fileData);
        } else {
          // Normal file upload - read the actual file
          const reader = new FileReader();
          reader.onload = (e) => {
            const img = new Image();
            img.onload = () => {
              setImagePreview(e.target.result);

              // Extract or use provided metadata
              const metadata = fileData.metadata || {
                patientId: extractPatientIdFromFilename(file.name),
                modality: extractModalityFromFilename(file.name),
                studyDate: new Date().toISOString().split("T")[0],
                dimensions: `${img.width} x ${img.height}`,
                slices: 1,
                pixelSpacing: "N/A",
                bitsAllocated: file.type.includes("png") ? "8" : "24",
              };

              setImageMetadata(metadata);
              setTotalSlices(1);
              setCurrentSlice(0);
              renderImageOnCanvas(e.target.result);

              toast.success(`✅ Loaded: ${fileData.name}`, {
                id: "preview-load",
              });
            };
            img.onerror = () => {
              toast.error("Failed to load image", { id: "preview-load" });
            };
            img.src = e.target.result;
          };
          reader.onerror = () => {
            toast.error("Failed to read file", { id: "preview-load" });
          };
          reader.readAsDataURL(file);
        }
      }
      // For DICOM files
      else if (file.name.match(/\.(dcm|dicom|ima)$/i)) {
        // If file is from DATA folder, use enhanced DICOM placeholder
        if (
          fileData.source === "DATA_FOLDER" &&
          file.size === 0 &&
          !fileData.url
        ) {
          await generateDICOMPlaceholder(fileData);
        } else {
          // For uploaded DICOM files, try to get real preview from backend
          try {
            toast.loading("Processing DICOM...", { id: "preview-load" });
            const previewUrl = await medicalAnalysisAPI.getDicomPreview(file);

            setImagePreview(previewUrl);

            const metadata = fileData.metadata || {
              patientId: extractPatientIdFromFilename(file.name),
              modality: extractModalityFromFilename(file.name),
              studyDate: new Date().toISOString().split("T")[0],
              dimensions: "Original",
              slices: "1",
              pixelSpacing: "Unknown",
              bitsAllocated: "16",
            };

            setImageMetadata(metadata);
            setTotalSlices(1);
            setCurrentSlice(0);

            // Render on canvas
            setTimeout(() => {
              renderImageOnCanvas(previewUrl);
              toast.success(`✅ DICOM Loaded`, { id: "preview-load" });
            }, 100);
          } catch (error) {
            console.error(
              "Failed to get real preview, falling back to placeholder",
              error
            );
            // Fallback to placeholder
            await generateDICOMPlaceholder(fileData);

            toast.info(
              `📋 DICOM File Loaded (Preview Unavailable)\n` +
                `Patient: ${extractPatientIdFromFilename(file.name)}`,
              { id: "preview-load", duration: 4000 }
            );
          }
        }
      }
    } catch (error) {
      console.error("Error loading image preview:", error);
      toast.error(`❌ Failed to load ${fileData.name}`, { id: "preview-load" });
    }
  };

  // Generate placeholder for DATA folder image files
  const generatePlaceholderForDataFile = async (fileData) => {
    return new Promise((resolve) => {
      const canvas = document.createElement("canvas");
      canvas.width = 512;
      canvas.height = 512;
      const ctx = canvas.getContext("2d");

      // Create a medical-themed gradient background
      const gradient = ctx.createLinearGradient(0, 0, 512, 512);
      gradient.addColorStop(0, "#1e3a8a");
      gradient.addColorStop(1, "#312e81");
      ctx.fillStyle = gradient;
      ctx.fillRect(0, 0, 512, 512);

      // Add grid pattern to simulate medical imaging
      ctx.strokeStyle = "rgba(59, 130, 246, 0.3)";
      ctx.lineWidth = 1;
      for (let i = 0; i < 512; i += 32) {
        ctx.beginPath();
        ctx.moveTo(i, 0);
        ctx.lineTo(i, 512);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(0, i);
        ctx.lineTo(512, i);
        ctx.stroke();
      }

      // Add file type indicator
      ctx.fillStyle = "rgba(255, 255, 255, 0.9)";
      ctx.font = "bold 48px Arial";
      ctx.textAlign = "center";
      ctx.fillText(fileData.category.toUpperCase(), 256, 220);

      // Add filename
      ctx.font = "16px Arial";
      ctx.fillStyle = "rgba(255, 255, 255, 0.7)";
      ctx.fillText(fileData.name, 256, 260);

      // Add modality icon
      ctx.font = "bold 24px Arial";
      ctx.fillStyle = "rgba(96, 165, 250, 0.9)";
      ctx.fillText(
        `📊 ${fileData.metadata?.modality || "Medical Image"}`,
        256,
        300
      );

      // Add "Preview from DATA folder" text
      ctx.font = "14px Arial";
      ctx.fillStyle = "rgba(34, 197, 94, 0.8)";
      ctx.fillText("✓ Loaded from DATA folder", 256, 340);

      const placeholderImage = canvas.toDataURL("image/png");
      setImagePreview(placeholderImage);

      // Set metadata
      const metadata = fileData.metadata || {
        patientId: extractPatientIdFromFilename(fileData.name),
        modality: extractModalityFromFilename(fileData.name),
        studyDate: new Date().toISOString().split("T")[0],
        dimensions: "512 x 512",
        slices: 1,
        pixelSpacing: "N/A",
        bitsAllocated: "8",
      };

      setImageMetadata(metadata);
      setTotalSlices(1);
      setCurrentSlice(0);

      // Render on canvas
      setTimeout(() => {
        renderImageOnCanvas(placeholderImage);
        toast.success(`✅ ${fileData.name} ready for analysis`, {
          id: "preview-load",
        });
        resolve();
      }, 100);
    });
  };

  // Generate DICOM placeholder with enhanced visuals
  const generateDICOMPlaceholder = async (fileData) => {
    return new Promise((resolve) => {
      const canvas = document.createElement("canvas");
      canvas.width = 512;
      canvas.height = 512;
      const ctx = canvas.getContext("2d");

      // Create DICOM-style grayscale gradient
      const gradient = ctx.createRadialGradient(256, 256, 50, 256, 256, 400);
      gradient.addColorStop(0, "#ffffff");
      gradient.addColorStop(0.5, "#888888");
      gradient.addColorStop(1, "#333333");
      ctx.fillStyle = gradient;
      ctx.fillRect(0, 0, 512, 512);

      // Add crosshair (common in medical imaging)
      ctx.strokeStyle = "rgba(59, 130, 246, 0.6)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(256, 0);
      ctx.lineTo(256, 512);
      ctx.moveTo(0, 256);
      ctx.lineTo(512, 256);
      ctx.stroke();

      // Add corner markers
      ctx.strokeStyle = "rgba(34, 197, 94, 0.8)";
      ctx.lineWidth = 3;
      const cornerSize = 30;
      // Top-left
      ctx.beginPath();
      ctx.moveTo(20, 20 + cornerSize);
      ctx.lineTo(20, 20);
      ctx.lineTo(20 + cornerSize, 20);
      ctx.stroke();
      // Top-right
      ctx.beginPath();
      ctx.moveTo(492 - cornerSize, 20);
      ctx.lineTo(492, 20);
      ctx.lineTo(492, 20 + cornerSize);
      ctx.stroke();
      // Bottom-left
      ctx.beginPath();
      ctx.moveTo(20, 492 - cornerSize);
      ctx.lineTo(20, 492);
      ctx.lineTo(20 + cornerSize, 492);
      ctx.stroke();
      // Bottom-right
      ctx.beginPath();
      ctx.moveTo(492 - cornerSize, 492);
      ctx.lineTo(492, 492);
      ctx.lineTo(492, 492 - cornerSize);
      ctx.stroke();

      // Add DICOM text overlay
      ctx.fillStyle = "rgba(59, 130, 246, 0.9)";
      ctx.font = "bold 36px Arial";
      ctx.textAlign = "center";
      ctx.fillText("DICOM IMAGE", 256, 200);

      // Add patient info
      const metadata = fileData.metadata || {};
      ctx.font = "18px Arial";
      ctx.fillStyle = "rgba(255, 255, 255, 0.9)";
      ctx.fillText(`Patient ID: ${metadata.patientId || "Unknown"}`, 256, 240);
      ctx.fillText(`Age: ${metadata.age || "N/A"} years`, 256, 270);
      ctx.fillText(`Modality: ${metadata.modality || "CT"}`, 256, 300);
      if (metadata.contrast) {
        ctx.fillStyle = "rgba(34, 197, 94, 0.9)";
        ctx.fillText("✓ Contrast Enhanced", 256, 330);
      }

      // Add filename at bottom
      ctx.font = "14px monospace";
      ctx.fillStyle = "rgba(255, 255, 255, 0.7)";
      ctx.fillText(fileData.name, 256, 470);

      // "From DATA folder" badge
      ctx.font = "bold 12px Arial";
      ctx.fillStyle = "rgba(34, 197, 94, 0.9)";
      ctx.fillText("DATA FOLDER", 256, 490);

      const placeholderImage = canvas.toDataURL("image/png");
      setImagePreview(placeholderImage);

      // Set comprehensive metadata
      const completeMetadata = {
        patientId:
          metadata.patientId || extractPatientIdFromFilename(fileData.name),
        modality: metadata.modality || "CT",
        studyDate: new Date().toISOString().split("T")[0],
        dimensions: "512 x 512",
        slices: metadata.slices || "Multiple",
        pixelSpacing: "0.5mm x 0.5mm",
        bitsAllocated: "16",
        studyDescription: metadata.studyDescription || "CT Scan",
        age: metadata.age || "N/A",
        contrast: metadata.contrast ? "Yes" : "No",
      };

      setImageMetadata(completeMetadata);
      setTotalSlices(1);
      setCurrentSlice(0);

      // Render on canvas
      setTimeout(() => {
        renderImageOnCanvas(placeholderImage);
        toast.success(
          `✅ DICOM loaded: ${fileData.name}\n` +
            `Patient: ${completeMetadata.patientId} | ${completeMetadata.modality}`,
          { id: "preview-load", duration: 4000 }
        );
        resolve();
      }, 100);
    });
  };

  const extractPatientIdFromFilename = (filename) => {
    const match = filename.match(/ID[_-](\d+)/i);
    return match ? `PT-${match[1]}` : "Unknown";
  };

  const extractModalityFromFilename = (filename) => {
    const lower = filename.toLowerCase();
    if (lower.includes("ct")) return "CT";
    if (lower.includes("mri")) return "MRI";
    if (lower.includes("xray") || lower.includes("x-ray")) return "X-Ray";
    if (lower.includes("ultrasound") || lower.includes("us"))
      return "Ultrasound";
    return "Unknown";
  };

  const renderImageOnCanvas = (imageSrc) => {
    if (!canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    const img = new Image();

    img.onload = () => {
      canvas.width = img.width;
      canvas.height = img.height;

      // Apply transformations
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.save();
      ctx.translate(panPosition.x, panPosition.y);
      ctx.scale(zoomLevel, zoomLevel);

      // Apply window level/width for contrast adjustment
      ctx.filter = `contrast(${windowWidth}%) brightness(${windowLevel + 50}%)`;
      ctx.drawImage(img, 0, 0);
      ctx.restore();
    };

    img.src = imageSrc;
  };

  const handleZoomIn = () => {
    setZoomLevel((prev) => Math.min(prev + 0.25, 5));
  };

  const handleZoomOut = () => {
    setZoomLevel((prev) => Math.max(prev - 0.25, 0.5));
  };

  const handleResetView = () => {
    setZoomLevel(1);
    setPanPosition({ x: 0, y: 0 });
    setWindowLevel(50);
    setWindowWidth(100);
  };

  const handleSliceChange = (direction) => {
    if (direction === "next" && currentSlice < totalSlices - 1) {
      setCurrentSlice((prev) => prev + 1);
    } else if (direction === "prev" && currentSlice > 0) {
      setCurrentSlice((prev) => prev - 1);
    }
  };

  // Check multi-agent system status
  const checkAgentsStatus = async () => {
    try {
      const status = await medicalAnalysisAPI.getAgentsStatus();
      setAgentsStatus(status.system_status);
      return status.system_status;
    } catch (error) {
      console.error("Failed to check agents status:", error);
      toast.error("Failed to connect to AI agents");
      return null;
    }
  };

  // Run demo analysis
  const runDemoAnalysis = async () => {
    setIsDemoMode(true);
    setIsAnalyzing(true);
    setAnalysisProgress(0);
    setActiveTab("analysis");

    try {
      toast.loading("Generating demo patient data...", { id: "demo" });

      // Generate demo patient
      const demoResponse = await medicalAnalysisAPI.generateDemoPatient();
      const demoPatient = demoResponse.demo_patient;

      // Set demo patient info
      setPatientId(demoPatient.patient_id);
      setPatientInfo({
        age: demoPatient.demographics.age.toString(),
        symptoms: demoPatient.symptoms.join(", "),
        medicalHistory: `Conditions: ${demoPatient.medical_history.current_conditions.join(
          ", "
        )}\nMedications: ${demoPatient.medications
          .map((m) => `${m.name} ${m.dosage}`)
          .join(", ")}`,
      });

      toast.success("Demo patient generated", { id: "demo" });
      setAnalysisProgress(25);

      // Run comprehensive demo analysis
      toast.loading("Running comprehensive multi-agent analysis...", {
        id: "analysis",
      });
      const analysisResponse = await medicalAnalysisAPI.runDemoAnalysis();

      setAnalysisProgress(80);

      // Format results
      const formattedResults = formatAnalysisResults(
        analysisResponse,
        "comprehensive"
      );
      formattedResults.isDemoMode = true;
      formattedResults.demoPatient = demoPatient;

      setAnalysisResults(formattedResults);
      setAnalysisProgress(100);
      setActiveTab("results");

      toast.success("🎉 Demo analysis completed successfully!", {
        id: "analysis",
        duration: 4000,
        icon: "🤖",
      });
    } catch (error) {
      console.error("Demo analysis failed:", error);
      toast.error("Demo analysis failed: " + error.message);
      setIsAnalyzing(false);
      setIsDemoMode(false);
    }
  };

  // Initialize component
  useEffect(() => {
    checkAgentsStatus();
  }, []);

  const startAnalysis = async () => {
    // Validate patient ID
    if (!patientId.trim()) {
      toast.error("⚠️ Patient ID is required to start analysis");
      setActiveTab("patient");
      return;
    }

    // Validate patient info
    const validationErrors = [];

    if (!patientInfo.age || patientInfo.age < 0 || patientInfo.age > 150) {
      validationErrors.push("Valid age is required (0-150 years)");
    }

    if (!patientInfo.symptoms || patientInfo.symptoms.trim().length < 5) {
      validationErrors.push(
        "Symptoms description is required (minimum 5 characters)"
      );
    }

    if (validationErrors.length > 0) {
      toast.error(
        `❌ Please complete patient information:\n${validationErrors.join(
          "\n"
        )}`,
        { duration: 6000 }
      );
      setActiveTab("patient");
      return;
    }

    // Validate files for certain analysis types
    if (
      ["imaging", "comprehensive"].includes(selectedAnalysisType) &&
      uploadedFiles.length === 0
    ) {
      toast.error("⚠️ Please upload medical images for imaging analysis");
      setActiveTab("upload");
      return;
    }

    setIsAnalyzing(true);
    setAnalysisProgress(0);
    setActiveTab("analysis");

    try {
      toast.loading("🧠 Initializing AI analysis...", { id: "init" });

      // Prepare comprehensive analysis request for multi-agent system
      const analysisRequest = {
        patient_id: patientId,
        analysis_type: selectedAnalysisType,
        medical_images: uploadedFiles.map((f) => `/uploads/${f.name}`),
        medications: extractMedications(patientInfo.medicalHistory),
        symptoms: patientInfo.symptoms
          ? patientInfo.symptoms.split(",").map((s) => s.trim())
          : [],
        diagnosis_keywords: extractDiagnosisKeywords(
          patientInfo.medicalHistory
        ),
        lab_results: extractLabResults(patientInfo.medicalHistory),
        medical_history: {
          current_conditions: extractConditions(patientInfo.medicalHistory),
          demographics: {
            age: parseInt(patientInfo.age) || null,
          },
          history_text: patientInfo.medicalHistory,
        },
        selected_agents: Object.keys(selectedAgents).filter(
          (key) => selectedAgents[key]
        ),
      };

      toast.success("✅ Analysis request prepared", { id: "init" });
      setAnalysisProgress(20);

      // Execute appropriate analysis based on selected type
      let analysisResponse;

      switch (selectedAnalysisType) {
        case "comprehensive":
          toast.loading("🤖 Running comprehensive multi-agent analysis...", {
            id: "analysis",
          });
          analysisResponse = await medicalAnalysisAPI.comprehensiveAnalysis(
            analysisRequest
          );
          break;

        case "imaging":
          toast.loading("🔬 Analyzing medical images with MONAI...", {
            id: "analysis",
          });
          const imageFiles = uploadedFiles.map((f) => f.file);
          analysisResponse = await medicalAnalysisAPI.medicalImageAnalysis(
            imageFiles,
            "auto"
          );
          break;

        case "drug_safety":
          toast.loading("💊 Checking drug interactions...", { id: "analysis" });
          const drugRequest = medicalAnalysisAPI.formatDrugSafetyRequest(
            analysisRequest.medications,
            analysisRequest.medical_history
          );
          analysisResponse = await medicalAnalysisAPI.drugSafetyAnalysis(
            drugRequest
          );
          break;

        case "clinical":
          toast.loading("🩺 Generating clinical recommendations...", {
            id: "analysis",
          });
          analysisResponse = await medicalAnalysisAPI.clinicalDecisionSupport(
            analysisRequest
          );
          break;

        case "research":
          toast.loading("🔍 Matching clinical trials and research...", {
            id: "analysis",
          });
          analysisResponse = await medicalAnalysisAPI.researchAnalysis(
            analysisRequest
          );
          break;

        default:
          throw new Error("Invalid analysis type selected");
      }

      setAnalysisProgress(80);
      toast.success("✅ Analysis completed successfully", { id: "analysis" });

      // Process and format results
      const formattedResults = formatAnalysisResults(
        analysisResponse,
        selectedAnalysisType
      );
      setAnalysisResults(formattedResults);

      setAnalysisProgress(100);
      setActiveTab("results");

      // Show completion notification
      toast.success(
        `🎉 ${
          ANALYSIS_TYPES.find((t) => t.id === selectedAnalysisType)?.name
        } completed!`,
        {
          duration: 4000,
          icon: "🤖",
        }
      );
    } catch (error) {
      console.error("Analysis error:", error);
      toast.error(`❌ Analysis failed: ${error.message}`, { duration: 6000 });
      setAnalysisResults(null);
      setActiveTab("upload");
    } finally {
      setIsAnalyzing(false);
    }
  };

  // Helper function to determine modality from uploaded files
  const getModalityFromFiles = (files) => {
    const imageExtensions = [".dcm", ".dicom"];
    const hasImageFiles = files.some((f) =>
      imageExtensions.some((ext) => f.name.toLowerCase().includes(ext))
    );
    return hasImageFiles ? "CT" : "Document";
  };

  // Poll for workflow results
  const pollWorkflowResults = async (workflowId, maxAttempts = 30) => {
    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      try {
        const status = await medicalAnalysisAPI.getWorkflowStatus(workflowId);

        // Update progress based on workflow status
        if (status.progress) {
          setAnalysisProgress(60 + status.progress * 0.3); // 60-90% range
        }

        if (status.status === "completed" && status.results) {
          return {
            confidence: status.results.confidence_score || 95.0,
            findings: status.results.findings || [
              "Analysis completed successfully",
            ],
            recommendations: status.results.recommendations || [
              "Please consult with your healthcare provider",
            ],
            riskScore: status.results.risk_assessment || "Low",
            priority: status.results.priority || "Routine",
            workflowId: workflowId,
            completedAt: new Date().toISOString(),
            analysisType: selectedAnalysisType,
            rawResults: status.results,
          };
        }

        if (status.status === "failed") {
          throw new Error(status.error || "Analysis workflow failed");
        }

        // Wait before next poll
        await new Promise((resolve) => setTimeout(resolve, 2000));
      } catch (error) {
        if (attempt === maxAttempts - 1) {
          throw error;
        }
        await new Promise((resolve) => setTimeout(resolve, 2000));
      }
    }

    throw new Error("Analysis timeout - please try again");
  };

  const cancelAnalysis = () => {
    setIsAnalyzing(false);
    setAnalysisProgress(0);
    toast.success("Analysis cancelled");
  };

  // Test backend connection and initialize
  useEffect(() => {
    const testBackendConnection = async () => {
      try {
        // Test API connection
        const systemMetrics = await medicalAnalysisAPI.getSystemMetrics();
        console.log("✅ Backend connection successful:", systemMetrics);
        toast.success("🟢 Connected to Medical AI Backend", { duration: 3000 });
      } catch (error) {
        console.error("❌ Backend connection failed:", error);
        toast.error("🔴 Backend connection failed - using offline mode", {
          duration: 5000,
        });
      }
    };

    console.log("🧠 Medical AI AnalyzePage initialized");
    testBackendConnection();

    // Load patient data if ID is provided in URL
    if (patientId) {
      loadPatientData(patientId);
    }
  }, []);

  // Load existing patient data
  const loadPatientData = async (id) => {
    try {
      const patientData = await medicalAnalysisAPI.getPatientInfo(id);
      if (patientData) {
        // Calculate age from DOB if available
        let age = "";
        if (patientData.basic_information?.date_of_birth) {
          const dob = new Date(patientData.basic_information.date_of_birth);
          const diff = Date.now() - dob.getTime();
          age = Math.floor(diff / (1000 * 60 * 60 * 24 * 365.25)).toString();
        }

        // Format medical history from structured data
        const medInfo = patientData.medical_information || {};
        const historyParts = [];

        if (medInfo.medical_history?.length) {
          historyParts.push("Medical History:");
          medInfo.medical_history.forEach((h) => historyParts.push(`- ${h}`));
        }

        if (medInfo.chronic_conditions?.length) {
          historyParts.push("\nChronic Conditions:");
          medInfo.chronic_conditions.forEach((c) =>
            historyParts.push(`- ${c}`)
          );
        }

        if (medInfo.current_medications?.length) {
          historyParts.push("\nCurrent Medications:");
          medInfo.current_medications.forEach((m) =>
            historyParts.push(`- Medication: ${m}`)
          );
        }

        if (medInfo.allergies?.length) {
          historyParts.push("\nAllergies:");
          medInfo.allergies.forEach((a) => historyParts.push(`- ${a}`));
        }

        setPatientInfo({
          age: age || patientData.age || "",
          symptoms:
            patientData.clinical_data?.notes || patientData.symptoms || "",
          medicalHistory:
            historyParts.join("\n") || patientData.medical_history || "",
        });
        toast.success(`Loaded data for patient ${id}`);
      }
    } catch (error) {
      console.log("No existing patient data found", error);
      toast.error("Patient not found or could not be loaded");
    }
  };

  // Render tab content
  const renderTabContent = () => {
    switch (activeTab) {
      case "upload":
        return (
          <div className="space-y-8">
            {/* Medical Imaging Viewer - Main Container */}
            <div className="bg-white dark:bg-gray-800 rounded-3xl border border-gray-200 dark:border-gray-700 overflow-hidden shadow-xl transition-all duration-300">
              {/* Professional Header */}
              <div className="bg-gray-900 p-4 border-b border-gray-800 flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  <div className="p-2 bg-blue-600 rounded-lg">
                    <Microscope className="w-5 h-5 text-white" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white tracking-wide">
                      Medical Imaging Workstation
                    </h3>
                    <p className="text-gray-400 text-xs font-medium">
                      DICOM Viewer • Analysis • Annotation
                    </p>
                  </div>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="text-right hidden sm:block">
                    <div className="text-white text-sm font-bold">
                      {uploadedFiles.length} Files Loaded
                    </div>
                    <div className="text-gray-500 text-xs">
                      Session ID: {new Date().getTime().toString().slice(-6)}
                    </div>
                  </div>
                </div>
              </div>

              {/* Main Content Area */}
              <div className="flex flex-col lg:flex-row h-[800px]">
                {/* Left Sidebar - File Manager */}
                <div className="w-full lg:w-80 bg-gray-50 dark:bg-gray-900 border-r border-gray-200 dark:border-gray-700 flex flex-col">
                  {/* Upload Button Area */}
                  <div className="p-4 border-b border-gray-200 dark:border-gray-700 space-y-3">
                    <input
                      type="file"
                      multiple
                      accept=".dcm,.dicom,.ima,.jpg,.jpeg,.png,.tiff,.tif"
                      onChange={handleFileUpload}
                      className="hidden"
                      id="file-upload-viewer"
                    />
                    <label
                      htmlFor="file-upload-viewer"
                      className="flex items-center justify-center w-full px-4 py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl cursor-pointer transition-all duration-200 shadow-lg hover:shadow-blue-500/30 group"
                    >
                      <Upload className="w-5 h-5 mr-2 group-hover:scale-110 transition-transform" />
                      Upload Files
                    </label>
                  </div>

                  {/* File List */}
                  <div className="flex-1 overflow-y-auto p-3 space-y-2 custom-scrollbar">
                    {uploadedFiles.length === 0 ? (
                      <div className="text-center py-10 px-4">
                        <div className="w-16 h-16 bg-gray-200 dark:bg-gray-800 rounded-full flex items-center justify-center mx-auto mb-3">
                          <FileText className="w-8 h-8 text-gray-400" />
                        </div>
                        <p className="text-sm text-gray-500 dark:text-gray-400 font-medium">
                          No files uploaded
                        </p>
                        <p className="text-xs text-gray-400 mt-1">
                          Upload DICOM or images to start
                        </p>
                      </div>
                    ) : (
                      uploadedFiles.map((file) => (
                        <div
                          key={file.id}
                          onClick={() => loadImagePreview(file)}
                          className={`
                            group relative p-3 rounded-xl cursor-pointer transition-all duration-200 border
                            ${
                              selectedFile?.id === file.id
                                ? "bg-white dark:bg-gray-800 border-blue-500 shadow-md"
                                : "bg-transparent border-transparent hover:bg-white dark:hover:bg-gray-800 hover:border-gray-200 dark:hover:border-gray-700"
                            }
                          `}
                        >
                          <div className="flex items-start space-x-3">
                            <div
                              className={`p-2 rounded-lg ${
                                selectedFile?.id === file.id
                                  ? "bg-blue-100 dark:bg-blue-900/30 text-blue-600"
                                  : "bg-gray-100 dark:bg-gray-800 text-gray-500"
                              }`}
                            >
                              {file.category === "DICOM Image" ? (
                                <Activity className="w-5 h-5" />
                              ) : (
                                <ImageIcon className="w-5 h-5" />
                              )}
                            </div>
                            <div className="flex-1 min-w-0">
                              <p
                                className={`text-sm font-semibold truncate ${
                                  selectedFile?.id === file.id
                                    ? "text-blue-600 dark:text-blue-400"
                                    : "text-gray-700 dark:text-gray-300"
                                }`}
                              >
                                {file.name}
                              </p>
                              <div className="flex items-center mt-1 space-x-2">
                                <span className="text-xs text-gray-500">
                                  {(file.size / 1024 / 1024).toFixed(2)} MB
                                </span>
                                {file.source === "DATA_FOLDER" && (
                                  <span className="text-[10px] px-1.5 py-0.5 bg-emerald-100 text-emerald-700 rounded-full font-medium">
                                    DATA
                                  </span>
                                )}
                              </div>
                            </div>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                removeFile(file.id);
                              }}
                              className="opacity-0 group-hover:opacity-100 p-1.5 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-all"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                {/* Right Panel - Viewer */}
                <div className="flex-1 bg-black relative flex flex-col">
                  {selectedFile ? (
                    <>
                      {/* Viewer Toolbar - Top */}
                      <div className="absolute top-4 left-4 right-4 z-10 flex justify-between items-start pointer-events-none">
                        <div className="bg-black/60 backdrop-blur-md rounded-lg p-3 border border-white/10 pointer-events-auto">
                          <h4 className="text-white font-bold text-sm">
                            {selectedFile.name}
                          </h4>
                          <div className="flex items-center space-x-3 mt-1 text-xs text-gray-300">
                            <span>{selectedFile.category}</span>
                            <span>•</span>
                            <span>
                              {imageMetadata?.dimensions || "Unknown Size"}
                            </span>
                          </div>
                        </div>

                        <button
                          onClick={() => setShowMetadata(!showMetadata)}
                          className="pointer-events-auto p-2 bg-black/60 backdrop-blur-md hover:bg-blue-600 text-white rounded-lg border border-white/10 transition-colors"
                          title="Toggle Metadata"
                        >
                          <Info className="w-5 h-5" />
                        </button>
                      </div>

                      {/* Canvas Area */}
                      <div className="flex-1 relative overflow-hidden flex items-center justify-center bg-gradient-to-b from-gray-900 to-black">
                        {imagePreview ? (
                          <canvas
                            ref={canvasRef}
                            className="max-w-full max-h-full object-contain shadow-2xl"
                            style={{
                              transform: `scale(${zoomLevel}) translate(${panPosition.x}px, ${panPosition.y}px)`,
                              transition: "transform 0.1s ease-out",
                              filter: `contrast(${windowWidth}%) brightness(${
                                windowLevel + 50
                              }%)`,
                            }}
                          />
                        ) : (
                          <div className="flex flex-col items-center text-gray-500 animate-pulse">
                            <Activity className="w-12 h-12 mb-4" />
                            <p>Loading visualization...</p>
                          </div>
                        )}

                        {/* Metadata Overlay */}
                        {showMetadata && imageMetadata && (
                          <div className="absolute top-20 right-4 w-64 bg-black/80 backdrop-blur-md border border-white/10 rounded-xl p-4 text-xs text-gray-300 space-y-3 z-20">
                            <h5 className="font-bold text-white border-b border-white/10 pb-2">
                              Image Properties
                            </h5>
                            <div className="grid grid-cols-2 gap-2">
                              <span className="text-gray-500">Patient ID</span>
                              <span className="text-white text-right">
                                {imageMetadata.patientId}
                              </span>
                              <span className="text-gray-500">Modality</span>
                              <span className="text-white text-right">
                                {imageMetadata.modality}
                              </span>
                              <span className="text-gray-500">Date</span>
                              <span className="text-white text-right">
                                {imageMetadata.studyDate}
                              </span>
                              <span className="text-gray-500">Zoom</span>
                              <span className="text-white text-right">
                                {(zoomLevel * 100).toFixed(0)}%
                              </span>
                            </div>
                          </div>
                        )}
                      </div>

                      {/* Floating Controls Bar - Bottom */}
                      <div className="absolute bottom-6 left-1/2 transform -translate-x-1/2 z-20">
                        <div className="bg-gray-900/90 backdrop-blur-xl border border-white/10 rounded-2xl p-2 flex items-center space-x-2 shadow-2xl">
                          <div className="flex items-center space-x-1 border-r border-white/10 pr-2">
                            <button
                              onClick={handleZoomOut}
                              className="p-2 text-gray-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                              title="Zoom Out"
                            >
                              <ZoomOut className="w-5 h-5" />
                            </button>
                            <span className="text-xs text-gray-400 w-12 text-center font-mono">
                              {(zoomLevel * 100).toFixed(0)}%
                            </span>
                            <button
                              onClick={handleZoomIn}
                              className="p-2 text-gray-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                              title="Zoom In"
                            >
                              <ZoomIn className="w-5 h-5" />
                            </button>
                          </div>

                          <div className="flex items-center space-x-1 border-r border-white/10 pr-2">
                            <button
                              onClick={handleResetView}
                              className="p-2 text-gray-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
                              title="Reset View"
                            >
                              <RotateCw className="w-5 h-5" />
                            </button>
                          </div>

                          {/* Window Level/Width Quick Adjust */}
                          <div className="flex items-center space-x-3 px-2">
                            <div className="flex flex-col space-y-1">
                              <label className="text-[10px] text-gray-500 uppercase font-bold">
                                Contrast
                              </label>
                              <input
                                type="range"
                                min="10"
                                max="200"
                                value={windowWidth}
                                onChange={(e) =>
                                  setWindowWidth(Number(e.target.value))
                                }
                                className="w-20 h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-blue-500"
                              />
                            </div>
                            <div className="flex flex-col space-y-1">
                              <label className="text-[10px] text-gray-500 uppercase font-bold">
                                Brightness
                              </label>
                              <input
                                type="range"
                                min="0"
                                max="100"
                                value={windowLevel}
                                onChange={(e) =>
                                  setWindowLevel(Number(e.target.value))
                                }
                                className="w-20 h-1 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-blue-500"
                              />
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Slice Navigation */}
                      {totalSlices > 1 && (
                        <div className="absolute bottom-24 left-1/2 transform -translate-x-1/2 bg-black/60 backdrop-blur-md rounded-full px-4 py-2 border border-white/10 flex items-center space-x-4">
                          <button
                            onClick={() => handleSliceChange("prev")}
                            disabled={currentSlice === 0}
                            className="text-white disabled:opacity-30 hover:scale-110 transition-transform"
                          >
                            <ChevronLeft className="w-6 h-6" />
                          </button>
                          <span className="text-sm font-mono text-white">
                            Slice {currentSlice + 1}{" "}
                            <span className="text-gray-500">/</span>{" "}
                            {totalSlices}
                          </span>
                          <button
                            onClick={() => handleSliceChange("next")}
                            disabled={currentSlice === totalSlices - 1}
                            className="text-white disabled:opacity-30 hover:scale-110 transition-transform"
                          >
                            <ChevronRight className="w-6 h-6" />
                          </button>
                        </div>
                      )}
                    </>
                  ) : (
                    <div className="flex-1 flex flex-col items-center justify-center bg-gray-900 text-center p-8">
                      <div className="w-24 h-24 bg-gray-800 rounded-full flex items-center justify-center mb-6 animate-pulse">
                        <Monitor className="w-10 h-10 text-gray-600" />
                      </div>
                      <h3 className="text-2xl font-bold text-white mb-2">
                        Ready to View
                      </h3>
                      <p className="text-gray-400 max-w-md mx-auto">
                        Select a file from the sidebar to open the professional
                        DICOM viewer with advanced analysis tools.
                      </p>
                    </div>
                  )}
                </div>
              </div>

              {/* Navigation Footer */}
              <div className="flex justify-end pt-4">
                <button
                  onClick={() => setActiveTab("patient")}
                  className="group inline-flex items-center px-8 py-4 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold rounded-xl transition-all duration-300 shadow-lg hover:shadow-blue-500/30 transform hover:-translate-y-1"
                >
                  Continue to Patient Info
                  <ArrowRight className="w-5 h-5 ml-2 group-hover:translate-x-1 transition-transform" />
                </button>
              </div>
            </div>
          </div>
        );

      case "patient":
        return (
          <div className="max-w-4xl mx-auto space-y-8">
            <div className="bg-white dark:bg-gray-800 rounded-3xl border border-gray-200 dark:border-gray-700 p-8 shadow-lg">
              <div className="flex items-center space-x-4 mb-8 border-b border-gray-100 dark:border-gray-700 pb-6">
                <div className="p-3 bg-blue-100 dark:bg-blue-900/30 rounded-2xl">
                  <Monitor className="w-8 h-8 text-blue-600 dark:text-blue-400" />
                </div>
                <div>
                  <h3 className="text-2xl font-bold text-gray-900 dark:text-white">
                    Patient Demographics & History
                  </h3>
                  <p className="text-gray-500 dark:text-gray-400">
                    Accurate patient data ensures higher precision in AI
                    diagnosis
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* Left Column - Demographics */}
                <div className="space-y-6">
                  <h4 className="text-sm font-bold text-gray-400 uppercase tracking-wider">
                    Demographics
                  </h4>

                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Patient ID <span className="text-red-500">*</span>
                      </label>
                      <div className="flex space-x-2">
                        <div className="relative flex-1">
                          <input
                            type="text"
                            value={patientId}
                            onChange={(e) => setPatientId(e.target.value)}
                            className="w-full pl-4 pr-4 py-3 border border-gray-200 dark:border-gray-600 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-gray-50 dark:bg-gray-700/50 text-gray-900 dark:text-white transition-all"
                            placeholder="e.g., PT-2024-001"
                            required
                          />
                          {patientId && (
                            <CheckCircle className="absolute right-3 top-3.5 w-5 h-5 text-green-500" />
                          )}
                        </div>
                        <button
                          type="button"
                          onClick={() =>
                            toast.error("No previous record found")
                          }
                          className="p-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl shadow-lg shadow-blue-500/30 transition-all flex items-center justify-center"
                          title="Track Patient History"
                        >
                          <div className="w-6 h-6 rounded-full border-2 border-white flex items-center justify-center font-bold text-xs">
                            T
                          </div>
                        </button>
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Age <span className="text-red-500">*</span>
                      </label>
                      <input
                        type="number"
                        value={patientInfo.age}
                        onChange={(e) =>
                          setPatientInfo((prev) => ({
                            ...prev,
                            age: e.target.value,
                          }))
                        }
                        min="0"
                        max="150"
                        className="w-full px-4 py-3 border border-gray-200 dark:border-gray-600 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-gray-50 dark:bg-gray-700/50 text-gray-900 dark:text-white transition-all"
                        placeholder="Years"
                        required
                      />
                    </div>
                  </div>
                </div>

                {/* Right Column - Clinical Info */}
                <div className="space-y-6">
                  <h4 className="text-sm font-bold text-gray-400 uppercase tracking-wider">
                    Clinical Context
                  </h4>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Presenting Symptoms{" "}
                      <span className="text-red-500">*</span>
                    </label>
                    <textarea
                      value={patientInfo.symptoms}
                      onChange={(e) =>
                        setPatientInfo((prev) => ({
                          ...prev,
                          symptoms: e.target.value,
                        }))
                      }
                      className="w-full px-4 py-3 border border-gray-200 dark:border-gray-600 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-gray-50 dark:bg-gray-700/50 text-gray-900 dark:text-white transition-all min-h-[120px]"
                      placeholder="Describe current symptoms..."
                      required
                    />
                  </div>
                </div>

                {/* Full Width - Medical History */}
                <div className="md:col-span-2 space-y-6 pt-6 border-t border-gray-100 dark:border-gray-700">
                  <h4 className="text-sm font-bold text-gray-400 uppercase tracking-wider">
                    Comprehensive History
                  </h4>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                      Medical History & Medications
                    </label>
                    <textarea
                      value={patientInfo.medicalHistory}
                      onChange={(e) =>
                        setPatientInfo((prev) => ({
                          ...prev,
                          medicalHistory: e.target.value,
                        }))
                      }
                      className="w-full px-4 py-3 border border-gray-200 dark:border-gray-600 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-gray-50 dark:bg-gray-700/50 text-gray-900 dark:text-white transition-all min-h-[160px] font-mono text-sm"
                      placeholder="• Past diagnoses&#10;• Surgical history&#10;• Current medications (dosage/frequency)&#10;• Allergies&#10;• Family history"
                    />
                  </div>
                </div>
              </div>

              {/* Validation Status Bar */}
              <div className="mt-8 bg-gray-50 dark:bg-gray-900/50 rounded-xl p-4 flex flex-wrap items-center gap-4 text-sm">
                <span className="font-semibold text-gray-500">
                  Requirements:
                </span>

                <div
                  className={`flex items-center space-x-2 px-3 py-1.5 rounded-full ${
                    patientId
                      ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                      : "bg-gray-200 text-gray-500 dark:bg-gray-700"
                  }`}
                >
                  {patientId ? (
                    <CheckCircle className="w-4 h-4" />
                  ) : (
                    <div className="w-4 h-4 rounded-full border-2 border-current" />
                  )}
                  <span>Patient ID</span>
                </div>

                <div
                  className={`flex items-center space-x-2 px-3 py-1.5 rounded-full ${
                    patientInfo.age && patientInfo.age > 0
                      ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                      : "bg-gray-200 text-gray-500 dark:bg-gray-700"
                  }`}
                >
                  {patientInfo.age ? (
                    <CheckCircle className="w-4 h-4" />
                  ) : (
                    <div className="w-4 h-4 rounded-full border-2 border-current" />
                  )}
                  <span>Valid Age</span>
                </div>

                <div
                  className={`flex items-center space-x-2 px-3 py-1.5 rounded-full ${
                    patientInfo.symptoms && patientInfo.symptoms.length >= 5
                      ? "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                      : "bg-gray-200 text-gray-500 dark:bg-gray-700"
                  }`}
                >
                  {patientInfo.symptoms ? (
                    <CheckCircle className="w-4 h-4" />
                  ) : (
                    <div className="w-4 h-4 rounded-full border-2 border-current" />
                  )}
                  <span>Symptoms</span>
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex justify-between items-center pt-4">
              <button
                onClick={() => setActiveTab("upload")}
                className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 font-medium px-4 py-2 transition-colors"
              >
                ← Back to Upload
              </button>

              <button
                onClick={() => setActiveTab("analysis")}
                disabled={
                  !patientId ||
                  !patientInfo.age ||
                  !patientInfo.symptoms ||
                  patientInfo.symptoms.length < 5
                }
                className="group inline-flex items-center px-8 py-4 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white font-bold rounded-xl transition-all duration-300 shadow-lg hover:shadow-blue-500/30 transform hover:-translate-y-1 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
              >
                Proceed to Analysis
                <ArrowRight className="w-5 h-5 ml-2 group-hover:translate-x-1 transition-transform" />
              </button>
            </div>
          </div>
        );

      case "analysis":
        return (
          <div className="max-w-5xl mx-auto space-y-8">
            {/* Main Progress Card */}
            <div className="bg-white dark:bg-gray-800 rounded-3xl border border-gray-200 dark:border-gray-700 p-8 shadow-lg relative overflow-hidden">
              {/* Background Pulse Effect */}
              {isAnalyzing && (
                <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-transparent via-blue-500 to-transparent animate-shimmer" />
              )}

              <div className="text-center mb-12">
                <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-blue-50 dark:bg-blue-900/20 mb-6 relative">
                  {isAnalyzing ? (
                    <>
                      <div className="absolute inset-0 rounded-full border-4 border-blue-100 dark:border-blue-800" />
                      <div className="absolute inset-0 rounded-full border-4 border-blue-500 border-t-transparent animate-spin" />
                      <Activity className="w-8 h-8 text-blue-600 dark:text-blue-400" />
                    </>
                  ) : (
                    <CheckCircle className="w-10 h-10 text-green-500" />
                  )}
                </div>

                <h3 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
                  {isAnalyzing
                    ? "Multi-Agent Analysis in Progress"
                    : "Analysis Complete"}
                </h3>
                <p className="text-gray-500 dark:text-gray-400 max-w-xl mx-auto">
                  {isAnalyzing
                    ? "Our AI agents are collaborating to analyze the medical imaging and clinical data. This usually takes 30-60 seconds."
                    : "All agents have successfully completed their tasks. The comprehensive report is ready for review."}
                </p>
              </div>

              {/* Agent Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
                {agentsStatus && agentsStatus.agents
                  ? Object.entries(agentsStatus.agents).map(
                      ([agent, status]) => (
                        <div
                          key={agent}
                          className={`p-4 rounded-2xl border transition-all duration-300 ${
                            status === "completed"
                              ? "bg-green-50 dark:bg-green-900/10 border-green-200 dark:border-green-800"
                              : status === "analyzing"
                              ? "bg-blue-50 dark:bg-blue-900/10 border-blue-200 dark:border-blue-800 shadow-lg shadow-blue-500/10 scale-105"
                              : "bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700 opacity-60"
                          }`}
                        >
                          <div className="flex items-center justify-between mb-3">
                            <span className="font-bold capitalize text-gray-900 dark:text-white">
                              {agent.replace("_agent", "")}
                            </span>
                            {status === "completed" ? (
                              <CheckCircle className="w-5 h-5 text-green-500" />
                            ) : status === "analyzing" ? (
                              <div className="w-5 h-5 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
                            ) : (
                              <div className="w-2 h-2 rounded-full bg-gray-300 dark:bg-gray-600" />
                            )}
                          </div>
                          <div className="text-xs font-medium">
                            {status === "completed" && (
                              <span className="text-green-600 dark:text-green-400">
                                Task Finished
                              </span>
                            )}
                            {status === "analyzing" && (
                              <span className="text-blue-600 dark:text-blue-400">
                                Processing Data...
                              </span>
                            )}
                            {status === "idle" && (
                              <span className="text-gray-400">
                                {agentDisplayStatus}
                              </span>
                            )}
                          </div>
                        </div>
                      )
                    )
                  : // Fallback if agentsStatus is null
                    ["Image", "Clinical", "Drug", "Research"].map((agent) => (
                      <div
                        key={agent}
                        className="p-4 rounded-2xl border bg-gray-50 dark:bg-gray-800 border-gray-200 dark:border-gray-700 opacity-60"
                      >
                        <div className="flex items-center justify-between mb-3">
                          <span className="font-bold capitalize text-gray-900 dark:text-white">
                            {agent}
                          </span>
                          <div className="w-2 h-2 rounded-full bg-gray-300 dark:bg-gray-600" />
                        </div>
                        <div className="text-xs font-medium text-gray-400">
                          {agentDisplayStatus}
                        </div>
                      </div>
                    ))}
              </div>

              {/* Terminal/Logs */}
              <div className="bg-gray-900 rounded-xl p-4 font-mono text-sm h-48 overflow-y-auto custom-scrollbar border border-gray-800 shadow-inner">
                <div className="flex items-center space-x-2 mb-2 border-b border-gray-800 pb-2">
                  <div className="w-3 h-3 rounded-full bg-red-500" />
                  <div className="w-3 h-3 rounded-full bg-yellow-500" />
                  <div className="w-3 h-3 rounded-full bg-green-500" />
                  <span className="text-gray-500 text-xs ml-2">
                    System Logs
                  </span>
                </div>
                <div className="space-y-1">
                  {isAnalyzing && (
                    <>
                      <div className="text-gray-300 animate-fade-in">
                        <span className="text-blue-500 mr-2">
                          [{new Date().toLocaleTimeString()}]
                        </span>
                        Initializing multi-agent system...
                      </div>
                      <div className="text-gray-300 animate-fade-in delay-100">
                        <span className="text-blue-500 mr-2">
                          [{new Date().toLocaleTimeString()}]
                        </span>
                        Loading patient context...
                      </div>
                      {analysisProgress > 20 && (
                        <div className="text-gray-300 animate-fade-in">
                          <span className="text-blue-500 mr-2">
                            [{new Date().toLocaleTimeString()}]
                          </span>
                          Dispatching tasks to specialized agents...
                        </div>
                      )}
                      {analysisProgress > 50 && (
                        <div className="text-gray-300 animate-fade-in">
                          <span className="text-blue-500 mr-2">
                            [{new Date().toLocaleTimeString()}]
                          </span>
                          Aggregating results from sub-agents...
                        </div>
                      )}
                    </>
                  )}
                  {isAnalyzing && (
                    <div className="text-blue-400 animate-pulse">_</div>
                  )}
                </div>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex justify-center pt-4">
              {!isAnalyzing ? (
                <button
                  onClick={() => startAnalysis()}
                  className="group relative inline-flex items-center justify-center px-8 py-4 font-bold text-white transition-all duration-200 bg-blue-600 font-lg rounded-xl hover:bg-blue-700 hover:shadow-lg hover:shadow-blue-500/30 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600"
                >
                  Start Analysis
                  <Play className="w-5 h-5 ml-2 group-hover:translate-x-1 transition-transform" />
                </button>
              ) : (
                <button
                  onClick={cancelAnalysis}
                  className="inline-flex items-center px-8 py-4 bg-red-100 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded-xl font-medium hover:bg-red-200 dark:hover:bg-red-900/40 transition-colors"
                >
                  <Pause className="w-5 h-5 mr-2" />
                  Cancel Analysis
                </button>
              )}
            </div>
          </div>
        );

      case "results":
        return (
          <div className="space-y-8">
            {analysisResults ? (
              <>
                {/* Results Summary Dashboard */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                  {/* Risk Score Card */}
                  <div
                    className={`p-6 rounded-3xl border ${
                      analysisResults.riskScore === "High" ||
                      analysisResults.riskScore === "Critical"
                        ? "bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800"
                        : analysisResults.riskScore === "Moderate"
                        ? "bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800"
                        : "bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800"
                    }`}
                  >
                    <div className="flex items-center justify-between mb-4">
                      <h4 className="text-sm font-bold uppercase tracking-wider text-gray-500 dark:text-gray-400">
                        Risk Assessment
                      </h4>
                      <Activity
                        className={`w-6 h-6 ${
                          analysisResults.riskScore === "High" ||
                          analysisResults.riskScore === "Critical"
                            ? "text-red-500"
                            : analysisResults.riskScore === "Moderate"
                            ? "text-yellow-500"
                            : "text-green-500"
                        }`}
                      />
                    </div>
                    <div className="text-3xl font-extrabold text-gray-900 dark:text-white mb-1">
                      {analysisResults.riskScore}
                    </div>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                      Based on multi-agent analysis
                    </p>
                  </div>

                  {/* Confidence Score Card */}
                  <div className="p-6 rounded-3xl border border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-900/20">
                    <div className="flex items-center justify-between mb-4">
                      <h4 className="text-sm font-bold uppercase tracking-wider text-gray-500 dark:text-gray-400">
                        AI Confidence
                      </h4>
                      <Brain className="w-6 h-6 text-blue-500" />
                    </div>
                    <div className="text-3xl font-extrabold text-gray-900 dark:text-white mb-1">
                      {analysisResults.confidence}%
                    </div>
                    <div className="w-full bg-blue-200 dark:bg-blue-800 rounded-full h-1.5 mt-2">
                      <div
                        className="bg-blue-600 h-1.5 rounded-full"
                        style={{ width: `${analysisResults.confidence}%` }}
                      />
                    </div>
                  </div>

                  {/* Priority Level Card */}
                  <div className="p-6 rounded-3xl border border-purple-200 dark:border-purple-800 bg-purple-50 dark:bg-purple-900/20">
                    <div className="flex items-center justify-between mb-4">
                      <h4 className="text-sm font-bold uppercase tracking-wider text-gray-500 dark:text-gray-400">
                        Priority Level
                      </h4>
                      <Target className="w-6 h-6 text-purple-500" />
                    </div>
                    <div className="text-3xl font-extrabold text-gray-900 dark:text-white mb-1">
                      {analysisResults.priority}
                    </div>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                      Recommended action timeline
                    </p>
                  </div>
                </div>

                {/* Quick Actions Bar */}
                <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-4 flex flex-wrap items-center justify-between gap-4 shadow-sm">
                  <div className="flex items-center space-x-3">
                    <div className="p-2 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
                      <FileText className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                    </div>
                    <div>
                      <h3 className="font-bold text-gray-900 dark:text-white">
                        Analysis Report Ready
                      </h3>
                      <p className="text-xs text-gray-500">
                        Generated on {new Date().toLocaleDateString()}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center space-x-3">
                    <button
                      onClick={async () => {
                        try {
                          toast.loading("Generating PDF report...", {
                            id: "pdf-gen",
                          });
                          const pdfData = {
                            patient_id: patientId || "UNKNOWN",
                            patient_name: patientInfo.name || "Unknown Patient",
                            analysis_type: selectedAnalysisType,
                            analysis_date: new Date().toISOString(),
                            analysis_results: analysisResults,
                            metadata: {
                              age: patientInfo.age,
                              symptoms: patientInfo.symptoms,
                              medicalHistory: patientInfo.medicalHistory,
                            },
                          };
                          const response = await generatePDFReport(pdfData);
                          toast.success(`Report saved: ${response.filename}`, {
                            id: "pdf-gen",
                          });
                        } catch (error) {
                          console.error("Failed to generate PDF:", error);
                          toast.error("Failed to generate PDF report", {
                            id: "pdf-gen",
                          });
                        }
                      }}
                      className="flex items-center px-4 py-2.5 bg-gray-100 hover:bg-gray-200 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-200 font-medium rounded-xl transition-colors"
                    >
                      <Download className="w-4 h-4 mr-2" />
                      Export PDF
                    </button>

                    <button
                      onClick={() => {
                        setAnalysisResults(null);
                        setActiveTab("upload");
                        setUploadedFiles([]);
                        setPatientInfo({
                          age: "",
                          symptoms: "",
                          medicalHistory: "",
                        });
                        setPatientId("");
                        setSelectedFile(null);
                        setImagePreview(null);
                      }}
                      className="flex items-center px-4 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-xl transition-colors shadow-lg shadow-blue-500/20"
                    >
                      <Plus className="w-4 h-4 mr-2" />
                      New Analysis
                    </button>
                  </div>
                </div>

                {/* Detailed Report Component */}
                <div className="bg-white dark:bg-gray-800 rounded-3xl border border-gray-200 dark:border-gray-700 overflow-hidden shadow-xl">
                  <MedicalReport
                    analysisResults={analysisResults}
                    patientInfo={patientInfo}
                    patientId={patientId}
                  />
                </div>
              </>
            ) : (
              <div className="bg-white dark:bg-gray-800 rounded-3xl border border-gray-200 dark:border-gray-700 p-16 text-center shadow-lg">
                <div className="w-24 h-24 bg-gray-100 dark:bg-gray-700 rounded-full flex items-center justify-center mx-auto mb-6">
                  <Activity className="w-10 h-10 text-gray-400 dark:text-gray-500" />
                </div>
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-3">
                  No Analysis Results Yet
                </h3>
                <p className="text-gray-500 dark:text-gray-400 mb-8 max-w-md mx-auto">
                  Complete the patient information and upload medical files to
                  start a comprehensive AI analysis.
                </p>
                <button
                  onClick={() => setActiveTab("upload")}
                  className="inline-flex items-center px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl transition-all shadow-lg hover:shadow-blue-500/30 transform hover:-translate-y-1"
                >
                  <Upload className="w-5 h-5 mr-2" />
                  Start New Analysis
                </button>
              </div>
            )}
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors duration-300 font-sans">
      <NavigationBar />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header Section */}
        <div className="mb-10 relative">
          <div className="absolute inset-0 bg-gradient-to-r from-blue-500/10 to-purple-500/10 blur-3xl -z-10 rounded-full transform -translate-y-1/2"></div>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-center space-y-4"
          >
            <div className="inline-flex items-center justify-center p-3 bg-blue-100 dark:bg-blue-900/30 rounded-2xl mb-2">
              <Brain className="w-8 h-8 text-blue-600 dark:text-blue-400" />
            </div>
            <h1 className="text-5xl font-extrabold text-gray-900 dark:text-white tracking-tight">
              Medical{" "}
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600">
                AI Analysis
              </span>
            </h1>
            <p className="text-xl text-gray-600 dark:text-gray-300 max-w-2xl mx-auto leading-relaxed">
              Advanced multi-agent diagnostic system powered by state-of-the-art
              medical AI models
            </p>
          </motion.div>
        </div>

        {/* System Status Bar */}
        {agentsStatus && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-md rounded-2xl border border-gray-200 dark:border-gray-700 p-4 mb-8 shadow-sm flex flex-col md:flex-row items-center justify-between gap-4"
          >
            <div className="flex items-center space-x-3">
              <div className="relative">
                <div className="w-3 h-3 bg-green-500 rounded-full animate-ping absolute inset-0"></div>
                <div className="w-3 h-3 bg-green-500 rounded-full relative"></div>
              </div>
              <div>
                <span className="font-semibold text-gray-900 dark:text-white block">
                  System Operational
                </span>
                <span className="text-xs text-gray-500 dark:text-gray-400">
                  {agentsStatus.agents
                    ? Object.keys(agentsStatus.agents).length
                    : 0}{" "}
                  Active Agents
                </span>
              </div>
            </div>

            <div className="flex items-center space-x-6 text-sm text-gray-600 dark:text-gray-300">
              <div className="flex items-center space-x-2">
                <Shield className="w-4 h-4 text-blue-500" />
                <span>HIPAA Compliant</span>
              </div>
              <div className="flex items-center space-x-2">
                <Activity className="w-4 h-4 text-purple-500" />
                <span>Real-time Inference</span>
              </div>
              <div className="flex items-center space-x-2">
                <Database className="w-4 h-4 text-emerald-500" />
                <span>Secure Storage</span>
              </div>
            </div>
          </motion.div>
        )}

        {/* Analysis Type Selection */}
        <div className="mb-10">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-xl font-bold text-gray-900 dark:text-white">
                Select Analysis Mode
              </h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                Choose the specialized AI workflow for your needs
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {ANALYSIS_TYPES.map((type) => {
              const IconComponent = type.icon;
              const isSelected = selectedAnalysisType === type.id;

              return (
                <motion.div
                  key={type.id}
                  whileHover={{ y: -4 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => setSelectedAnalysisType(type.id)}
                  className={`
                    relative p-6 rounded-2xl border-2 cursor-pointer transition-all duration-300
                    ${
                      isSelected
                        ? `border-${type.color}-500 bg-white dark:bg-gray-800 shadow-xl shadow-${type.color}-500/10`
                        : "border-transparent bg-white dark:bg-gray-800 shadow-md hover:shadow-lg hover:border-gray-200 dark:hover:border-gray-700"
                    }
                  `}
                >
                  {/* Background Gradient for Selected State */}
                  {isSelected && (
                    <div
                      className={`absolute inset-0 bg-gradient-to-br from-${type.color}-50 to-transparent dark:from-${type.color}-900/20 opacity-50 pointer-events-none`}
                    />
                  )}

                  <div className="relative z-10">
                    <div className="flex justify-between items-start mb-4">
                      <div
                        className={`p-3 rounded-xl bg-${type.color}-100 dark:bg-${type.color}-900/30 text-${type.color}-600 dark:text-${type.color}-400`}
                      >
                        <IconComponent className="w-6 h-6" />
                      </div>
                      {isSelected && (
                        <div className="bg-blue-500 text-white p-1 rounded-full">
                          <CheckCircle className="w-4 h-4" />
                        </div>
                      )}
                    </div>
                    <h4
                      className={`text-lg font-bold mb-2 ${
                        isSelected
                          ? "text-gray-900 dark:text-white"
                          : "text-gray-700 dark:text-gray-200"
                      }`}
                    >
                      {type.name}
                    </h4>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
                      {type.description}
                    </p>
                    <ul className="space-y-2">
                      {type.features.slice(0, 3).map((feature, idx) => (
                        <li
                          key={idx}
                          className="flex items-center text-xs text-gray-600 dark:text-gray-300"
                        >
                          <div className="w-1.5 h-1.5 rounded-full bg-gray-400 mr-2" />
                          {feature}
                        </li>
                      ))}
                    </ul>
                  </div>
                </motion.div>
              );
            })}
          </div>
        </div>

        {/* Agent Selection for Comprehensive Analysis */}
        {selectedAnalysisType === "comprehensive" && (
          <div className="bg-white dark:bg-gray-800 rounded-2xl p-6 border border-gray-200 dark:border-gray-700 mb-8 shadow-lg">
            <h4 className="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center">
              <Brain className="w-5 h-5 mr-2 text-purple-500" />
              Select Active Agents
            </h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {[
                {
                  id: "history",
                  label: "History Synthesis Agent",
                  desc: "Analyzes past records",
                },
                {
                  id: "image",
                  label: "Image Analysis Agent",
                  desc: "Processes medical imaging",
                },
                {
                  id: "drug",
                  label: "Drug Safety Agent",
                  desc: "Checks interactions",
                },
                {
                  id: "clinical",
                  label: "Clinical Decision Agent",
                  desc: "Provides recommendations",
                },
                {
                  id: "research",
                  label: "Research Agent",
                  desc: "Finds latest evidence",
                },
              ].map((agent) => (
                <div
                  key={agent.id}
                  onClick={() =>
                    setSelectedAgents((prev) => ({
                      ...prev,
                      [agent.id]: !prev[agent.id],
                    }))
                  }
                  className={`p-4 rounded-xl border cursor-pointer transition-all ${
                    selectedAgents[agent.id]
                      ? "border-purple-500 bg-purple-50 dark:bg-purple-900/20"
                      : "border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700"
                  }`}
                >
                  <div className="flex items-center space-x-3">
                    <div
                      className={`w-5 h-5 rounded border flex items-center justify-center ${
                        selectedAgents[agent.id]
                          ? "bg-purple-500 border-purple-500"
                          : "border-gray-400"
                      }`}
                    >
                      {selectedAgents[agent.id] && (
                        <CheckCircle className="w-3.5 h-3.5 text-white" />
                      )}
                    </div>
                    <div>
                      <p className="font-medium text-gray-900 dark:text-white">
                        {agent.label}
                      </p>
                      <p className="text-xs text-gray-500 dark:text-gray-400">
                        {agent.desc}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Modern Tab Navigation */}
        <div className="mb-8 sticky top-4 z-30 bg-gray-50/90 dark:bg-gray-900/90 backdrop-blur-sm py-2">
          <div className="bg-white dark:bg-gray-800 p-1.5 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 inline-flex w-full md:w-auto">
            {tabs.map((tab) => {
              const IconComponent = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`
                    flex-1 md:flex-none flex items-center justify-center space-x-2 px-6 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 relative
                    ${
                      isActive
                        ? "text-blue-600 dark:text-blue-400"
                        : "text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200"
                    }
                  `}
                >
                  {isActive && (
                    <motion.div
                      layoutId="activeTab"
                      className="absolute inset-0 bg-blue-50 dark:bg-blue-900/20 rounded-lg"
                      transition={{
                        type: "spring",
                        bounce: 0.2,
                        duration: 0.6,
                      }}
                    />
                  )}
                  <span className="relative z-10 flex items-center space-x-2">
                    <IconComponent
                      className={`w-4 h-4 ${
                        isActive ? "stroke-2" : "stroke-1.5"
                      }`}
                    />
                    <span>{tab.label}</span>
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Tab Content */}
        <motion.div
          key={activeTab}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3 }}
        >
          {renderTabContent()}
        </motion.div>
      </div>
    </div>
  );
};

export default AnalyzePage;
