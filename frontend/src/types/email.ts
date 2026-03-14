export interface EmailSummary {
  id: number;
  message_id: string;
  subject: string | null;
  sender_name: string | null;
  sender_email: string | null;
  date_sent: string | null;
  gmail_labels: string | null;
  has_attachments: boolean;
  attachment_count: number;
  snippet: string | null;
}

export interface EmailDetail {
  id: number;
  message_id: string;
  in_reply_to: string | null;
  thread_id: string | null;
  gmail_labels: string | null;
  sender_name: string | null;
  sender_email: string | null;
  recipients: string | null;
  date_sent: string | null;
  date_timestamp: number | null;
  subject: string | null;
  body_text: string | null;
  body_html: string | null;
  has_attachments: boolean;
  attachment_count: number;
  attachments: AttachmentInfo[];
}

export interface AttachmentInfo {
  id: number;
  filename: string | null;
  content_type: string | null;
  size: number | null;
}

export interface Label {
  id: number;
  name: string;
  parent_name: string | null;
  email_count: number;
}

export interface SearchResponse {
  results: EmailSummary[];
  total: number;
  page: number;
  per_page: number;
  has_more: boolean;
}

export interface StatsResponse {
  total_emails: number;
  total_attachments: number;
  date_range_start: string | null;
  date_range_end: string | null;
  top_senders: { sender_email: string; sender_name: string; count: number }[];
  label_count: number;
}

export interface SearchFilters {
  q: string;
  page: number;
  per_page: number;
  date_from: string;
  date_to: string;
  sender: string;
  label: string;
  has_attachments: boolean | null;
}
