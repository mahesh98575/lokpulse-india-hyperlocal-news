export interface LocationBrief {
  id: number;
  lgd_code: string | null;
  slug: string;
  name: string;
  name_te: string | null;
  level: string;
  parent_id: number | null;
  latitude: number | null;
  longitude: number | null;
  is_launch_region: boolean;
}

export interface LocationDetail extends LocationBrief {
  iso_code?: string | null;
  geojson_source?: string | null;
  boundary_license?: string | null;
  aliases: string[];
  metadata_json: Record<string, unknown>;
  child_count: number;
  article_count: number;
}

export interface UserPreferences {
  preferred_language: "en" | "te";
  home_state_id: number | null;
  home_district_id: number | null;
  home_subdistrict_id: number | null;
  preferred_categories: string[];
  daily_digest_enabled: boolean;
  daily_digest_time: string;
  breaking_alerts_enabled: boolean;
  followed_story_alerts_enabled: boolean;
  notification_categories: string[];
  home_state: LocationBrief | null;
  home_district: LocationBrief | null;
  home_subdistrict: LocationBrief | null;
  followed_location_ids: number[];
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  is_email_verified: boolean;
  onboarding_completed: boolean;
  created_at: string;
  preferences: UserPreferences | null;
}

export interface ArticleLocation {
  location_id: number;
  lgd_code: string | null;
  slug: string;
  name: string;
  name_te: string | null;
  level: string;
  relation_type: string;
  confidence: number;
}

export interface ArticleImage {
  id: number;
  image_url: string;
  alt_text: string | null;
  attribution: string | null;
  license_status: string;
  is_primary: boolean;
}

export interface ArticleCard {
  id: number;
  event_id: number | null;
  original_url: string;
  original_language: string;
  headline: string;
  summary: string;
  category: string;
  content_kind: string;
  verification_status: string;
  editorial_status: string;
  is_sensitive: boolean;
  is_demo: boolean;
  is_breaking: boolean;
  publisher_name: string;
  published_at: string;
  available_languages: string[];
  primary_location: ArticleLocation | null;
  permitted_image: ArticleImage | null;
  is_bookmarked: boolean;
  recommendation_reason: string | null;
  translation_provider: string | null;
}

export interface ArticleTranslation {
  language: string;
  headline: string;
  summary: string;
  impact_summary_json: Record<string, unknown>;
  provider: string;
  is_verified: boolean;
}

export interface ArticleCorrection {
  id: number;
  field_changed: string;
  previous_value: string | null;
  new_value: string;
  reason: string;
  created_at: string;
}

export interface ArticleDetail extends ArticleCard {
  author: string | null;
  secondary_categories: string[];
  locations: ArticleLocation[];
  translations: ArticleTranslation[];
  images: ArticleImage[];
  entities_json: Record<string, unknown>;
  impact_summary_json: {
    confirmed_local_impact?: string;
    potential_impact?: string;
    unknowns?: string;
  };
  corrections: ArticleCorrection[];
  source_reuse_permission: string | null;
  is_official_source: boolean;
  related_regional_articles: ArticleCard[];
}

export interface NewsListResponse {
  items: ArticleCard[];
  total: number;
  page: number;
  page_size: number;
}

export interface VerificationClaim {
  id: number;
  claim_text: string;
  claim_status: string;
  notes: string | null;
}

export interface VerificationEvidence {
  id: number;
  claim_id: number | null;
  source_name: string;
  source_url: string | null;
  stance: string;
  excerpt: string;
  is_official: boolean;
}

export interface VerificationReport {
  article_id: number;
  status: string;
  independent_source_count: number;
  methodology_note: string;
  unresolved_questions: string | null;
  conflicting_info: string | null;
  verified_at: string | null;
  claims: VerificationClaim[];
  evidence: VerificationEvidence[];
}

export interface StoryUpdate {
  id: number;
  title: string;
  title_te: string | null;
  details: string;
  details_te: string | null;
  update_type: string;
  source_name: string;
  source_url: string | null;
  occurred_at: string;
}

export interface StorySummary {
  id: number;
  slug: string;
  title: string;
  title_te: string | null;
  summary: string;
  summary_te: string | null;
  category: string;
  status: string;
  is_demo: boolean;
  primary_location: LocationBrief | null;
  source_count: number;
  update_count: number;
  is_followed: boolean;
  created_at: string;
  updated_at: string;
}

export interface StoryTimeline extends StorySummary {
  updates: StoryUpdate[];
  articles: ArticleCard[];
}

export interface NewsSource {
  id: number;
  name: string;
  domain: string;
  source_type: string;
  feed_url: string | null;
  website_url: string | null;
  language: string;
  coverage_location_id: number | null;
  coverage_scope: string;
  reuse_permission: string;
  license_notes: string | null;
  is_official: boolean;
  reliability_tier: string;
  fetch_interval_minutes: number;
  last_fetched_at: string | null;
  last_error: string | null;
  is_active: boolean;
}

export interface LocalIssue {
  id: number;
  location_id: number;
  location_name: string | null;
  location_name_te: string | null;
  category: string;
  title: string;
  description: string;
  status: string;
  is_demo: boolean;
  created_at: string;
}

export interface DailyBriefing {
  district: LocationBrief;
  date: string;
  language: string;
  headline: string;
  overview: string;
  top_articles: ArticleCard[];
  official_notices: ArticleCard[];
  is_demo_included: boolean;
  audio_status: string;
}
