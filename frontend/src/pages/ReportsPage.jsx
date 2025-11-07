import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import {
  FileText,
  Download,
  Eye,
  Search,
  Filter,
  Calendar,
  User,
  Activity,
  TrendingUp,
  BarChart3,
  Clock,
  CheckCircle,
  AlertCircle,
  Printer,
  Share2,
  MoreVertical,
  ChevronDown,
  Brain,
  Microscope,
  Pill,
  Stethoscope,
  Heart,
  Plus,
  RefreshCw,
  Trash2,
  Archive,
  Star,
  Folder,
} from "lucide-react";
import NavigationBar from "../components/NavigationBar";
import { listReports, downloadReport, deleteReport, getReportStats, triggerDownload } from "../api/reports";
import toast from "react-hot-toast";

const ReportsPage = () => {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedFilter, setSelectedFilter] = useState("all");
  const [selectedDateRange, setSelectedDateRange] = useState("all");
  const [selectedReport, setSelectedReport] = useState(null);
  const [reports, setReports] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [stats, setStats] = useState(null);

  // Load reports from Output folder on mount
  useEffect(() => {
    loadReports();
    loadStats();
  }, []);

  const loadReports = async () => {
    try {
      setIsLoading(true);
      const data = await listReports({ limit: 100 });
      
      // Transform backend data to match UI format
      const transformedReports = data.map(report => ({
        id: report.report_id,
        title: `${report.analysis_type.replace('_', ' ').toUpperCase()} Analysis Report`,
        type: report.analysis_type,
        patient: report.patient_name,
        patientId: report.patient_id,
        date: report.created_at,
        status: "completed",
        filename: report.filename,
        fileSize: formatFileSize(report.file_size),
        filePath: report.file_path,
      }));
      
      setReports(transformedReports);
    } catch (error) {
      console.error("Failed to load reports:", error);
      toast.error("Failed to load reports from Output folder");
    } finally {
      setIsLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const data = await getReportStats();
      setStats(data);
    } catch (error) {
      console.error("Failed to load stats:", error);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  const handleDownload = async (reportId, filename) => {
    try {
      toast.loading("Downloading report...", { id: "download" });
      const blob = await downloadReport(reportId);
      triggerDownload(blob, filename);
      toast.success("Report downloaded successfully", { id: "download" });
    } catch (error) {
      console.error("Failed to download report:", error);
      toast.error("Failed to download report", { id: "download" });
    }
  };

  const handleDelete = async (reportId) => {
    if (!confirm("Are you sure you want to delete this report?")) return;
    
    try {
      toast.loading("Deleting report...", { id: "delete" });
      await deleteReport(reportId);
      toast.success("Report deleted successfully", { id: "delete" });
      loadReports(); // Reload list
      loadStats(); // Reload stats
    } catch (error) {
      console.error("Failed to delete report:", error);
      toast.error("Failed to delete report", { id: "delete" });
    }
  };

  // Report Types
  const reportTypes = [
    { id: "all", label: "All Reports", icon: FileText, color: "blue" },
    { id: "analysis", label: "AI Analysis", icon: Brain, color: "purple" },
    {
      id: "imaging",
      label: "Medical Imaging",
      icon: Microscope,
      color: "green",
    },
    { id: "drug", label: "Drug Safety", icon: Pill, color: "orange" },
    {
      id: "clinical",
      label: "Clinical Reports",
      icon: Stethoscope,
      color: "red",
    },
    {
      id: "diagnostic",
      label: "Diagnostic Results",
      icon: Activity,
      color: "cyan",
    },
  ];

  useEffect(() => {
    loadReportsWithFilters();
  }, [selectedFilter, selectedDateRange, searchQuery]);

  const loadReportsWithFilters = async () => {
    try {
      setIsLoading(true);
      const data = await listReports({ limit: 100 });
      
      // Transform backend data to match UI format
      let transformedReports = data.map(report => ({
        id: report.report_id,
        title: `${report.analysis_type.replace('_', ' ').toUpperCase()} Analysis Report`,
        type: report.analysis_type,
        patient: report.patient_name,
        patientId: report.patient_id,
        date: report.created_at,
        status: "completed",
        filename: report.filename,
        fileSize: formatFileSize(report.file_size),
        filePath: report.file_path,
        priority: "routine",
        confidence: 85,
        findings: 0,
        recommendations: 0,
        generatedBy: "Multi-Agent AI System"
      }));

      // Filter by type
      if (selectedFilter !== "all") {
        transformedReports = transformedReports.filter((r) => r.type === selectedFilter);
      }

      // Filter by date range
      if (selectedDateRange !== "all") {
        const now = new Date();
        transformedReports = transformedReports.filter((r) => {
          const reportDate = new Date(r.date);
          const diffTime = Math.abs(now - reportDate);
          const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

          switch (selectedDateRange) {
            case "today":
              return diffDays === 0;
            case "week":
              return diffDays <= 7;
            case "month":
              return diffDays <= 30;
            default:
              return true;
          }
        });
      }

      // Filter by search query
      if (searchQuery) {
        transformedReports = transformedReports.filter(
          (r) =>
            r.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
            r.patient.toLowerCase().includes(searchQuery.toLowerCase()) ||
            r.patientId.toLowerCase().includes(searchQuery.toLowerCase())
        );
      }
      
      setReports(transformedReports);
    } catch (error) {
      console.error("Failed to load reports:", error);
      toast.error("Failed to load reports from Output folder");
      setReports([]); // Set empty array on error
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case "completed":
        return "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-300";
      case "processing":
        return "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300";
      case "pending":
        return "bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-300";
      default:
        return "bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-300";
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case "urgent":
        return "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300";
      case "high":
        return "bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-300";
      case "routine":
        return "bg-blue-100 text-blue-700 dark:bg-blue-900/30 dark:text-blue-300";
      default:
        return "bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-300";
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const handleViewReport = (report) => {
    setSelectedReport(report);
    toast.success(`Opening report: ${report.title}`);
  };

  const handleDownloadReport = async (report) => {
    try {
      toast.loading("Downloading report...", { id: "download-report" });
      const blob = await downloadReport(report.id);
      triggerDownload(blob, report.filename);
      toast.success(`Downloaded: ${report.filename}`, { id: "download-report" });
    } catch (error) {
      console.error("Failed to download report:", error);
      toast.error("Failed to download report", { id: "download-report" });
    }
  };

  const handleDeleteReport = async (report) => {
    if (!confirm(`Are you sure you want to delete "${report.title}"?`)) return;
    
    try {
      toast.loading("Deleting report...", { id: "delete-report" });
      await deleteReport(report.id);
      toast.success("Report deleted successfully", { id: "delete-report" });
      loadReports(); // Reload the list
      if (stats) loadStats(); // Reload stats if they exist
    } catch (error) {
      console.error("Failed to delete report:", error);
      toast.error("Failed to delete report", { id: "delete-report" });
    }
  };

  const handlePrintReport = (report) => {
    toast.info("Print functionality coming soon");
  };

  const handleShareReport = (report) => {
    toast.info("Share functionality coming soon");
  };

  const handleNewAnalysis = () => {
    navigate("/diagnosis/new");
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 transition-colors duration-300">
      <NavigationBar />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex items-center justify-between"
          >
            <div>
              <h1 className="text-4xl font-bold text-gray-900 dark:text-gray-100 mb-2 flex items-center">
                📋 Medical Reports
                <button
                  onClick={() => {
                    loadReports();
                    if (stats) loadStats();
                    toast.success("Reports refreshed");
                  }}
                  className="ml-4 p-2 text-blue-600 hover:text-blue-700 hover:bg-blue-50 dark:hover:bg-blue-900/30 rounded-lg transition-all"
                  title="Refresh reports"
                >
                  <RefreshCw className="w-5 h-5" />
                </button>
              </h1>
              <p className="text-xl text-gray-600 dark:text-gray-400">
                Access and manage all AI-generated medical reports and analysis
                results
              </p>
              <div className="mt-2 flex items-center text-sm text-gray-500 dark:text-gray-400">
                <Folder className="w-4 h-4 mr-2" />
                <span>Output Folder: C:/Users/rkste/Desktop/Meadi-ai/Output</span>
              </div>
            </div>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleNewAnalysis}
              className="flex items-center space-x-2 px-6 py-3 bg-gradient-to-r from-blue-600 to-green-600 hover:from-blue-700 hover:to-green-700 text-white rounded-lg shadow-lg font-semibold transition-all"
            >
              <Plus className="w-5 h-5" />
              <span>New Analysis</span>
            </motion.button>
          </motion.div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-md border border-gray-200 dark:border-gray-700"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                  Total Reports
                </p>
                <p className="text-3xl font-bold text-gray-900 dark:text-gray-100">
                  {stats ? stats.total_reports : reports.length}
                </p>
              </div>
              <div className="p-3 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
                <FileText className="w-6 h-6 text-blue-600 dark:text-blue-400" />
              </div>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-md border border-gray-200 dark:border-gray-700"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                  Today
                </p>
                <p className="text-3xl font-bold text-gray-900 dark:text-gray-100">
                  3
                </p>
              </div>
              <div className="p-3 bg-green-100 dark:bg-green-900/30 rounded-lg">
                <Calendar className="w-6 h-6 text-green-600 dark:text-green-400" />
              </div>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-md border border-gray-200 dark:border-gray-700"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                  Avg Confidence
                </p>
                <p className="text-3xl font-bold text-gray-900 dark:text-gray-100">
                  91%
                </p>
              </div>
              <div className="p-3 bg-purple-100 dark:bg-purple-900/30 rounded-lg">
                <TrendingUp className="w-6 h-6 text-purple-600 dark:text-purple-400" />
              </div>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-md border border-gray-200 dark:border-gray-700"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                  High Priority
                </p>
                <p className="text-3xl font-bold text-gray-900 dark:text-gray-100">
                  3
                </p>
              </div>
              <div className="p-3 bg-orange-100 dark:bg-orange-900/30 rounded-lg">
                <AlertCircle className="w-6 h-6 text-orange-600 dark:text-orange-400" />
              </div>
            </div>
          </motion.div>
        </div>

        {/* Filters and Search */}
        <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-md border border-gray-200 dark:border-gray-700 mb-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {/* Search */}
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                placeholder="Search reports, patients, IDs..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100"
              />
            </div>

            {/* Filter by Type */}
            <div className="relative">
              <Filter className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
              <select
                value={selectedFilter}
                onChange={(e) => setSelectedFilter(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100"
              >
                {reportTypes.map((type) => (
                  <option key={type.id} value={type.id}>
                    {type.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Date Range */}
            <div className="relative">
              <Calendar className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
              <select
                value={selectedDateRange}
                onChange={(e) => setSelectedDateRange(e.target.value)}
                className="w-full pl-10 pr-4 py-2.5 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100"
              >
                <option value="all">All Time</option>
                <option value="today">Today</option>
                <option value="week">This Week</option>
                <option value="month">This Month</option>
              </select>
            </div>
          </div>
        </div>

        {/* Report Type Filters */}
        <div className="flex items-center space-x-3 mb-6 overflow-x-auto pb-2">
          {reportTypes.map((type) => {
            const Icon = type.icon;
            const isActive = selectedFilter === type.id;
            return (
              <motion.button
                key={type.id}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => setSelectedFilter(type.id)}
                className={`
                  flex items-center space-x-2 px-4 py-2 rounded-lg font-medium text-sm whitespace-nowrap transition-all
                  ${
                    isActive
                      ? `bg-${type.color}-100 text-${type.color}-700 dark:bg-${type.color}-900/30 dark:text-${type.color}-300 shadow-md`
                      : "bg-gray-100 text-gray-600 hover:bg-gray-200 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600"
                  }
                `}
              >
                <Icon className="w-4 h-4" />
                <span>{type.label}</span>
              </motion.button>
            );
          })}
        </div>

        {/* Reports List */}
        <div className="space-y-4">
          {isLoading ? (
            <div className="bg-white dark:bg-gray-800 rounded-lg p-12 text-center shadow-md border border-gray-200 dark:border-gray-700">
              <div className="w-16 h-16 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
              <p className="text-gray-600 dark:text-gray-400">
                Loading reports...
              </p>
            </div>
          ) : reports.length === 0 ? (
            <div className="bg-white dark:bg-gray-800 rounded-lg p-12 text-center shadow-md border border-gray-200 dark:border-gray-700">
              <FileText className="w-16 h-16 text-gray-400 dark:text-gray-500 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-2">
                No Reports Found
              </h3>
              <p className="text-gray-600 dark:text-gray-400 mb-6">
                No reports match your current filters
              </p>
              <button
                onClick={() => {
                  setSelectedFilter("all");
                  setSelectedDateRange("all");
                  setSearchQuery("");
                }}
                className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-all"
              >
                Clear Filters
              </button>
            </div>
          ) : (
            reports.map((report, index) => (
              <motion.div
                key={report.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-md border border-gray-200 dark:border-gray-700 hover:shadow-lg transition-all"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-start space-x-4">
                      {/* Report Icon */}
                      <div className="p-3 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
                        <FileText className="w-6 h-6 text-blue-600 dark:text-blue-400" />
                      </div>

                      {/* Report Details */}
                      <div className="flex-1">
                        <div className="flex items-start justify-between mb-3">
                          <div>
                            <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-1">
                              {report.title}
                            </h3>
                            <div className="flex items-center space-x-3 text-sm text-gray-600 dark:text-gray-400">
                              <span className="flex items-center">
                                <User className="w-4 h-4 mr-1" />
                                {report.patient}
                              </span>
                              <span>•</span>
                              <span>{report.patientId}</span>
                              <span>•</span>
                              <span className="flex items-center">
                                <Clock className="w-4 h-4 mr-1" />
                                {formatDate(report.date)}
                              </span>
                            </div>
                          </div>

                          {/* Status and Priority Badges */}
                          <div className="flex items-center space-x-2">
                            <span
                              className={`px-3 py-1 rounded-full text-xs font-semibold ${getStatusColor(
                                report.status
                              )}`}
                            >
                              {report.status}
                            </span>
                            <span
                              className={`px-3 py-1 rounded-full text-xs font-semibold ${getPriorityColor(
                                report.priority
                              )}`}
                            >
                              {report.priority}
                            </span>
                          </div>
                        </div>

                        {/* Report Metrics */}
                        <div className="grid grid-cols-4 gap-4 mb-4">
                          <div className="flex items-center space-x-2">
                            <TrendingUp className="w-4 h-4 text-green-600 dark:text-green-400" />
                            <div>
                              <p className="text-xs text-gray-600 dark:text-gray-400">
                                Confidence
                              </p>
                              <p className="text-sm font-semibold text-gray-900 dark:text-gray-100">
                                {report.confidence}%
                              </p>
                            </div>
                          </div>

                          <div className="flex items-center space-x-2">
                            <Activity className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                            <div>
                              <p className="text-xs text-gray-600 dark:text-gray-400">
                                Findings
                              </p>
                              <p className="text-sm font-semibold text-gray-900 dark:text-gray-100">
                                {report.findings}
                              </p>
                            </div>
                          </div>

                          <div className="flex items-center space-x-2">
                            <CheckCircle className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                            <div>
                              <p className="text-xs text-gray-600 dark:text-gray-400">
                                Recommendations
                              </p>
                              <p className="text-sm font-semibold text-gray-900 dark:text-gray-100">
                                {report.recommendations}
                              </p>
                            </div>
                          </div>

                          <div className="flex items-center space-x-2">
                            <Brain className="w-4 h-4 text-orange-600 dark:text-orange-400" />
                            <div>
                              <p className="text-xs text-gray-600 dark:text-gray-400">
                                Generated By
                              </p>
                              <p className="text-sm font-semibold text-gray-900 dark:text-gray-100 truncate">
                                {report.generatedBy}
                              </p>
                            </div>
                          </div>
                        </div>

                        {/* Actions */}
                        <div className="flex items-center space-x-3">
                          <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={() => handleViewReport(report)}
                            className="flex items-center space-x-2 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-all"
                          >
                            <Eye className="w-4 h-4" />
                            <span>View Report</span>
                          </motion.button>

                          <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={() => handleDownloadReport(report)}
                            className="flex items-center space-x-2 px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-all"
                          >
                            <Download className="w-4 h-4" />
                            <span>Download</span>
                          </motion.button>

                          <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={() => handlePrintReport(report)}
                            className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 dark:text-gray-400 dark:hover:text-gray-100 dark:hover:bg-gray-700 rounded-lg transition-all"
                          >
                            <Printer className="w-5 h-5" />
                          </motion.button>

                          <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={() => handleShareReport(report)}
                            className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 dark:text-gray-400 dark:hover:text-gray-100 dark:hover:bg-gray-700 rounded-lg transition-all"
                          >
                            <Share2 className="w-5 h-5" />
                          </motion.button>

                          <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={() => handleDeleteReport(report)}
                            className="p-2 text-red-600 hover:text-red-700 hover:bg-red-50 dark:text-red-400 dark:hover:text-red-300 dark:hover:bg-red-900/30 rounded-lg transition-all"
                            title="Delete report"
                          >
                            <Trash2 className="w-5 h-5" />
                          </motion.button>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </motion.div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default ReportsPage;
