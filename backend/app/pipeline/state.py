from typing import Any, TypedDict


class ArticlePipelineState(TypedDict, total=False):
    # Input
    headline: str
    summary: str
    source_name: str
    source_url: str
    canonical_url: str
    source_is_official: bool
    source_coverage_location_id: int | None
    language: str
    locations_catalog: list[dict[str, Any]]

    # Outputs populated by pipeline agents
    matched_locations: list[dict[str, Any]]
    category: str
    secondary_categories: list[str]
    content_kind: str
    entities: dict[str, Any]
    is_sensitive: bool
    verification_status: str
    impact_summary: dict[str, Any]
    editorial_status: str
    editorial_rationale: str
    pipeline_engine: str
    trace: list[str]
