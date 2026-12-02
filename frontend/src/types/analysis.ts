export type RiskLevel = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type RuleCategory = "SENDER" | "URL" | "CONTENT" | "HEADER";
export type AgreementStatus =
  | "AGREE_PHISHING"
  | "AGREE_BENIGN"
  | "DISAGREE_RULE_HIGHER"
  | "DISAGREE_ML_HIGHER"
  | "ML_UNAVAILABLE";

export interface AnalysisStatsResponse {
  total_analyses: number;
  average_risk_score: number;
  risk_level_counts: Record<string, number>;
  ml_phishing_count: number;
}

export interface ManualEmailRequest {
  sender: string;
  recipient?: string;
  subject: string;
  body: string;
}

export interface ExtractedUrlFeature {
  url: string;
  scheme: string;
  hostname: string | null;
  domain: string | null;
  is_ip_address: boolean;
  has_suspicious_structure: boolean;
  suspicious_reasons: string[];
}

export interface EmailMetadata {
  sender: string;
  sender_display_name: string | null;
  recipient: string | null;
  reply_to: string | null;
  return_path: string | null;
  subject: string;
  has_html: boolean;
  attachment_count: number;
  content_type: string;
}

export interface PreprocessedFeatures {
  normalized_text: string;
  urls: ExtractedUrlFeature[];
  url_count: number;
  sender_domain: string | null;
}

export interface RuleIndicator {
  rule_id: string;
  category: RuleCategory;
  title: string;
  description: string;
  severity: RiskLevel;
  evidence: string;
  confidence: number;
}

export interface MLPredictionResult {
  available: boolean;
  predicted_label: 0 | 1 | null;
  predicted_class: "benign" | "phishing" | null;
  phishing_probability: number | null;
  model_version: string;
  error_reason: string | null;
}

export interface CombinedRiskAssessmentResult {
  rule_risk_score: number;
  rule_risk_level: RiskLevel;
  rule_indicators: RuleIndicator[];
  rule_category_breakdown: Record<string, number>;
  ml_prediction: MLPredictionResult;
  final_risk_score: number;
  final_risk_level: RiskLevel;
  agreement_status: AgreementStatus;
  explanation: string;
}

export interface EmailAnalysisResponse {
  status: "processed";
  analysis_id: number | null;
  email_metadata: EmailMetadata;
  features: PreprocessedFeatures;
  risk_assessment: CombinedRiskAssessmentResult | null;
  message: string;
}


export interface AnalysisSummaryItem {
  id: number;
  user_id: number;
  sender_email: string;
  sender_display_name: string | null;
  subject: string;
  submission_method: string;
  rule_risk_score: number;
  rule_risk_level: RiskLevel;
  ml_predicted_label: number | null;
  ml_phishing_probability: number | null;
  final_risk_score: number;
  final_risk_level: RiskLevel;
  agreement_status: AgreementStatus;
  model_version: string;
  created_at: string;
}

export interface PaginatedAnalysisHistoryResponse {
  items: AnalysisSummaryItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface IndicatorDetailItem {
  id: number;
  rule_id: string;
  indicator_type: string;
  title: string;
  description: string;
  severity: RiskLevel;
  evidence: string;
}

export interface AnalysisDetailResponse extends AnalysisSummaryItem {
  indicators: IndicatorDetailItem[];
  rule_engine_result: Record<string, unknown> | null;
  ml_result: Record<string, unknown> | null;
  combined_decision: Record<string, unknown> | null;
}

export interface AuditLogItem {
  id: number;
  user_id: number | null;
  event_type: string;
  ip_address: string | null;
  timestamp: string;
  metadata: Record<string, unknown> | null;
}

export interface PaginatedAuditLogsResponse {
  items: AuditLogItem[];
  total: number;
  page: number;
  page_size: number;
}
