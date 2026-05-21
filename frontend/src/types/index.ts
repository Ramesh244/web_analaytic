export interface Dashboard {
  id: string;
  name: string;
  description: string | null;
  is_public: boolean;
  public_token: string | null;
  refresh_interval: number;
  widgets: Widget[];
  created_at: string;
}

export interface Widget {
  id: string;
  widget_type: "line" | "bar" | "pie" | "kpi" | "table";
  title: string;
  query_config: Record<string, unknown>;
  position: { x: number; y: number; w: number; h: number };
  time_range: string;
}

export interface AlertRule {
  id: string;
  name: string;
  metric: string;
  operator: string;
  threshold: number;
  duration_minutes: number;
  status: "active" | "triggered" | "resolved" | "muted";
  notification_channels: Record<string, unknown>;
  created_at: string;
}

export interface ApiKey {
  id: string;
  name: string;
  created_at: string;
  last_used_at: string | null;
  revoked_at: string | null;
}

export interface EventItem {
  id: string;
  event_name: string;
  source: string;
  properties: Record<string, unknown>;
  timestamp: string;
}