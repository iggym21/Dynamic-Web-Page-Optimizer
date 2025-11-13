"""
JSON schemas for structured outputs from the CRO optimization service.
These ensure consistent, parseable responses for downstream automation.
"""
from typing import List, Optional, Literal
from pydantic import BaseModel, Field, field_validator


class CurrentCopy(BaseModel):
    """Current page copy sections to optimize against."""
    hero_h1: str = Field(..., description="Main hero headline")
    hero_h2: Optional[str] = Field(None, description="Hero subheadline")
    subheads: List[str] = Field(default_factory=list, description="Section subheadings")
    bullets: List[str] = Field(default_factory=list, description="Feature/benefit bullet points")
    cta_text: str = Field(..., description="Call-to-action button text")
    meta_title: str = Field(..., description="SEO meta title")
    meta_description: str = Field(..., description="SEO meta description")


class AnalyticsSnapshot(BaseModel):
    """Conversion metrics and traffic context."""
    ctr: float = Field(..., ge=0, le=100, description="Click-through rate (%)")
    cvr: float = Field(..., ge=0, le=100, description="Conversion rate (%)")
    bounce_rate: float = Field(..., ge=0, le=100, description="Bounce rate (%)")
    time_on_page: float = Field(..., ge=0, description="Average time on page (seconds)")
    audience_segment: str = Field(..., description="e.g., 'paid_social', 'organic_search', 'returning_user'")
    traffic_source: str = Field(..., description="Traffic source identifier")
    sample_size: int = Field(..., ge=1, description="Number of visitors in sample")


class Persona(BaseModel):
    """Target persona for copy optimization."""
    name: str = Field(..., description="Persona name")
    primary_benefit: str = Field(..., description="Main value proposition")
    top_objections: List[str] = Field(default_factory=list, description="Common objections to address")
    differentiators: List[str] = Field(default_factory=list, description="Key differentiators")
    brand_voice: str = Field(..., description="Brand voice description (e.g., 'professional yet friendly')")


class Constraints(BaseModel):
    """Content constraints and guardrails."""
    max_meta_title_length: int = Field(default=60, ge=1, le=100)
    max_meta_description_length: int = Field(default=155, ge=1, le=200)
    max_hero_words: int = Field(default=12, ge=1, le=30)
    brand_tone: Literal["conservative", "balanced", "aggressive"] = Field(default="balanced")
    risk_level: Literal["low", "medium", "high"] = Field(default="low")
    banned_phrases: List[str] = Field(default_factory=list, description="Phrases to avoid")
    required_keywords: List[str] = Field(default_factory=list, description="Keywords that must appear")


class Variant(BaseModel):
    """A copy variant for A/B testing."""
    variant_id: str = Field(..., description="Unique identifier for this variant")
    section: str = Field(..., description="Section name (e.g., 'hero_h1', 'cta', 'meta_title')")
    content: str = Field(..., description="The variant copy")
    persuasion_lever: str = Field(..., description="e.g., 'social_proof', 'urgency', 'objection_handling'")
    hypothesis: str = Field(..., description="Why this variant should perform better")
    expected_impact: str = Field(..., description="Expected KPI impact (e.g., '+10% CVR')")
    risk_level: Literal["low", "medium", "high"] = Field(default="low")


class ABTest(BaseModel):
    """A/B test design and hypothesis."""
    test_id: str = Field(..., description="Unique test identifier")
    name: str = Field(..., description="Test name")
    hypothesis: str = Field(..., description="Clear hypothesis statement")
    primary_metric: str = Field(default="CVR", description="Primary success metric")
    secondary_metrics: List[str] = Field(default_factory=lambda: ["CTR", "bounce_rate"], description="Secondary metrics")
    variants: List[str] = Field(..., description="Variant IDs to test")
    sample_size_guidance: str = Field(..., description="Recommended sample size")
    duration_guidance: str = Field(..., description="Recommended test duration")
    success_criteria: str = Field(..., description="What constitutes a win")


class SEO(BaseModel):
    """SEO metadata."""
    title: str = Field(..., description="Meta title")
    description: str = Field(..., description="Meta description")
    keywords: List[str] = Field(default_factory=list, description="Target keywords")
    h1: str = Field(..., description="Primary H1")
    h2s: List[str] = Field(default_factory=list, description="H2 headings")
    
    @field_validator('title')
    @classmethod
    def validate_title_length(cls, v: str) -> str:
        if len(v) > 60:
            raise ValueError(f"Meta title exceeds 60 characters: {len(v)}")
        return v
    
    @field_validator('description')
    @classmethod
    def validate_description_length(cls, v: str) -> str:
        if len(v) > 155:
            raise ValueError(f"Meta description exceeds 155 characters: {len(v)}")
        return v


class QAFlag(BaseModel):
    """Content quality assurance flag."""
    flag_type: Literal["claims_risk", "compliance", "readability", "banned_phrase", "keyword_coverage", "seo", "length"]
    severity: Literal["error", "warning", "info"]
    message: str
    section: Optional[str] = None
    suggestion: Optional[str] = None


class Analysis(BaseModel):
    """Analysis of current copy performance."""
    current_strengths: List[str] = Field(default_factory=list, description="What's working well")
    current_weaknesses: List[str] = Field(default_factory=list, description="Areas for improvement")
    kpi_insights: str = Field(..., description="Insights from analytics snapshot")
    optimization_opportunities: List[str] = Field(default_factory=list, description="Specific opportunities")


class OptimizationRequest(BaseModel):
    """Request payload for /optimize endpoint."""
    current_copy: CurrentCopy
    analytics_snapshot: AnalyticsSnapshot
    persona: Persona
    constraints: Optional[Constraints] = Field(default_factory=Constraints)
    target_kpi: str = Field(default="CVR", description="Primary KPI to improve")
    target_improvement: str = Field(default="10%", description="Target improvement (e.g., '+10% CVR')")


class OptimizationResponse(BaseModel):
    """Structured response from /optimize endpoint."""
    analysis: Analysis
    variants: List[Variant]
    ab_tests: List[ABTest]
    seo: SEO
    qa_flags: List[QAFlag]
    risk_assessment: str = Field(..., description="Overall risk assessment")


class RenderRequest(BaseModel):
    """Request payload for /render endpoint."""
    variant_id: str
    variants: List[Variant]
    seo: SEO


class HTMLBlock(BaseModel):
    """HTML snippet for a page section."""
    section: str
    html: str
    css: Optional[str] = None


class RenderResponse(BaseModel):
    """Response from /render endpoint."""
    html_blocks: List[HTMLBlock]
    seo_metadata: SEO
    preview_url: Optional[str] = None

