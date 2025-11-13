"""
Core services for CRO optimization using OpenAI with structured outputs.
"""
import json
import os
from typing import List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv
from schemas import (
    OptimizationRequest, OptimizationResponse, RenderRequest, RenderResponse,
    Variant, ABTest, SEO, QAFlag, Analysis, HTMLBlock
)

load_dotenv()

# Check if demo mode is enabled
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"

if not DEMO_MODE:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
else:
    client = None


def get_optimization_system_prompt() -> str:
    """System prompt for CRO copy optimization."""
    return """You are a Conversion Rate Optimization (CRO) copy specialist. Your role is to:
1. Analyze current copy performance against provided analytics
2. Generate testable copy variants grounded in CRO best practices
3. Create clear A/B test hypotheses with measurable success criteria
4. Ensure all outputs comply with SEO best practices and brand guidelines
5. Flag any content risks or compliance issues

You must return structured JSON that matches the exact schema provided. All character limits and constraints must be strictly enforced."""


def get_optimization_user_prompt(request: OptimizationRequest) -> str:
    """Build user prompt from optimization request."""
    return f"""Analyze the current copy and generate optimization variants.

CURRENT COPY:
Hero H1: {request.current_copy.hero_h1}
Hero H2: {request.current_copy.hero_h2 or 'N/A'}
Subheads: {', '.join(request.current_copy.subheads) if request.current_copy.subheads else 'None'}
Bullets: {', '.join(request.current_copy.bullets) if request.current_copy.bullets else 'None'}
CTA: {request.current_copy.cta_text}
Meta Title: {request.current_copy.meta_title}
Meta Description: {request.current_copy.meta_description}

ANALYTICS SNAPSHOT:
- CTR: {request.analytics_snapshot.ctr}%
- CVR: {request.analytics_snapshot.cvr}%
- Bounce Rate: {request.analytics_snapshot.bounce_rate}%
- Time on Page: {request.analytics_snapshot.time_on_page}s
- Audience: {request.analytics_snapshot.audience_segment}
- Traffic Source: {request.analytics_snapshot.traffic_source}
- Sample Size: {request.analytics_snapshot.sample_size}

TARGET PERSONA:
- Name: {request.persona.name}
- Primary Benefit: {request.persona.primary_benefit}
- Top Objections: {', '.join(request.persona.top_objections) if request.persona.top_objections else 'None'}
- Differentiators: {', '.join(request.persona.differentiators) if request.persona.differentiators else 'None'}
- Brand Voice: {request.persona.brand_voice}

CONSTRAINTS:
- Meta Title Max: {request.constraints.max_meta_title_length} chars
- Meta Description Max: {request.constraints.max_meta_description_length} chars
- Hero Max Words: {request.constraints.max_hero_words}
- Brand Tone: {request.constraints.brand_tone}
- Risk Level: {request.constraints.risk_level}
- Banned Phrases: {', '.join(request.constraints.banned_phrases) if request.constraints.banned_phrases else 'None'}
- Required Keywords: {', '.join(request.constraints.required_keywords) if request.constraints.required_keywords else 'None'}

TARGET: Improve {request.target_kpi} by {request.target_improvement}

Generate:
1. Analysis of current copy strengths/weaknesses and KPI insights
2. 3-5 copy variants per major section (hero, CTA, meta) with different persuasion levers
3. 2-3 A/B test hypotheses with clear success criteria
4. SEO-optimized metadata
5. QA flags for any risks or issues

Ensure all variants:
- Address the target persona's needs and objections
- Use the specified brand voice
- Stay within character/word limits
- Include clear hypotheses for why they should perform better
- Avoid banned phrases and include required keywords where natural"""


def get_optimization_response_schema() -> Dict[str, Any]:
    """JSON schema for structured output from optimization."""
    return {
        "type": "object",
        "properties": {
            "analysis": {
                "type": "object",
                "properties": {
                    "current_strengths": {"type": "array", "items": {"type": "string"}},
                    "current_weaknesses": {"type": "array", "items": {"type": "string"}},
                    "kpi_insights": {"type": "string"},
                    "optimization_opportunities": {"type": "array", "items": {"type": "string"}}
                },
                "required": ["current_strengths", "current_weaknesses", "kpi_insights", "optimization_opportunities"]
            },
            "variants": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "variant_id": {"type": "string"},
                        "section": {"type": "string"},
                        "content": {"type": "string"},
                        "persuasion_lever": {"type": "string"},
                        "hypothesis": {"type": "string"},
                        "expected_impact": {"type": "string"},
                        "risk_level": {"type": "string", "enum": ["low", "medium", "high"]}
                    },
                    "required": ["variant_id", "section", "content", "persuasion_lever", "hypothesis", "expected_impact", "risk_level"]
                }
            },
            "ab_tests": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "test_id": {"type": "string"},
                        "name": {"type": "string"},
                        "hypothesis": {"type": "string"},
                        "primary_metric": {"type": "string"},
                        "secondary_metrics": {"type": "array", "items": {"type": "string"}},
                        "variants": {"type": "array", "items": {"type": "string"}},
                        "sample_size_guidance": {"type": "string"},
                        "duration_guidance": {"type": "string"},
                        "success_criteria": {"type": "string"}
                    },
                    "required": ["test_id", "name", "hypothesis", "primary_metric", "secondary_metrics", "variants", "sample_size_guidance", "duration_guidance", "success_criteria"]
                }
            },
            "seo": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "maxLength": 60},
                    "description": {"type": "string", "maxLength": 155},
                    "keywords": {"type": "array", "items": {"type": "string"}},
                    "h1": {"type": "string"},
                    "h2s": {"type": "array", "items": {"type": "string"}}
                },
                "required": ["title", "description", "keywords", "h1", "h2s"]
            },
            "qa_flags": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "flag_type": {"type": "string", "enum": ["claims_risk", "compliance", "readability", "banned_phrase", "keyword_coverage", "seo", "length"]},
                        "severity": {"type": "string", "enum": ["error", "warning", "info"]},
                        "message": {"type": "string"},
                        "section": {"type": "string"},
                        "suggestion": {"type": "string"}
                    },
                    "required": ["flag_type", "severity", "message"]
                }
            },
            "risk_assessment": {"type": "string"}
        },
        "required": ["analysis", "variants", "ab_tests", "seo", "qa_flags", "risk_assessment"]
    }


async def optimize_copy(request: OptimizationRequest) -> OptimizationResponse:
    """Generate optimized copy variants using OpenAI with structured outputs."""
    from openai import APIError, RateLimitError, APIConnectionError
    
    # Use demo mode if enabled or if API key is not set
    api_key = os.getenv("OPENAI_API_KEY")
    if DEMO_MODE or not api_key or api_key == "your_openai_api_key_here":
        from demo_mode import generate_demo_response
        return generate_demo_response(request)
    
    if client is None:
        raise Exception("OpenAI client not initialized. Please check your API key.")
    
    try:
        # Try with structured outputs (beta API)
        try:
            response = client.beta.chat.completions.create(
                model="gpt-4o-2024-08-06",  # Use model that supports structured outputs
                messages=[
                    {"role": "system", "content": get_optimization_system_prompt()},
                    {"role": "user", "content": get_optimization_user_prompt(request)}
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "optimization_response",
                        "strict": True,
                        "schema": get_optimization_response_schema()
                    }
                },
                temperature=0.7,
                max_tokens=4000
            )
        except AttributeError:
            # Fallback to regular API if beta not available
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": get_optimization_system_prompt() + "\n\nIMPORTANT: You must return valid JSON matching this exact schema."},
                    {"role": "user", "content": get_optimization_user_prompt(request) + "\n\nReturn your response as valid JSON matching the schema provided in the system prompt."}
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=4000
            )
        
        content = response.choices[0].message.content
        data = json.loads(content)
        
        # Validate and add QA flags
        response_obj = OptimizationResponse(**data)
        qa_flags = validate_and_flag_content(response_obj, request)
        response_obj.qa_flags.extend(qa_flags)
        
        return response_obj
        
    except RateLimitError as e:
        error_msg = str(e)
        if "insufficient_quota" in error_msg.lower() or "quota" in error_msg.lower():
            raise Exception(
                "OpenAI API Quota Exceeded: You've exceeded your current OpenAI API quota. "
                "Please check your plan and billing details at https://platform.openai.com/account/billing. "
                "You may need to add payment information or upgrade your plan."
            )
        else:
            raise Exception(f"OpenAI Rate Limit Error: {error_msg}. Please try again later.")
    except APIError as e:
        error_code = getattr(e, 'code', None)
        error_type = getattr(e, 'type', None)
        if error_code == "insufficient_quota" or error_type == "insufficient_quota":
            raise Exception(
                "OpenAI API Quota Exceeded: You've exceeded your current OpenAI API quota. "
                "Please check your plan and billing details at https://platform.openai.com/account/billing. "
                "You may need to add payment information or upgrade your plan."
            )
        raise Exception(f"OpenAI API Error ({error_code or error_type}): {str(e)}")
    except APIConnectionError as e:
        raise Exception(f"OpenAI API Connection Error: {str(e)}. Please check your internet connection.")
    except json.JSONDecodeError as e:
        raise Exception(f"Failed to parse JSON response: {str(e)}")
    except Exception as e:
        # Check if it's an OpenAI error in the message
        error_str = str(e).lower()
        if "quota" in error_str or "insufficient" in error_str:
            raise Exception(
                "OpenAI API Quota Exceeded: You've exceeded your current OpenAI API quota. "
                "Please check your plan and billing details at https://platform.openai.com/account/billing. "
                "You may need to add payment information or upgrade your plan."
            )
        raise Exception(f"OpenAI API error: {str(e)}")


def validate_and_flag_content(response: OptimizationResponse, request: OptimizationRequest) -> List[QAFlag]:
    """Validate content against constraints and generate QA flags."""
    flags = []
    constraints = request.constraints
    
    # Validate SEO metadata
    if len(response.seo.title) > constraints.max_meta_title_length:
        flags.append(QAFlag(
            flag_type="length",
            severity="error",
            message=f"Meta title exceeds {constraints.max_meta_title_length} characters",
            section="seo.title",
            suggestion=f"Shorten to {constraints.max_meta_title_length} characters or less"
        ))
    
    if len(response.seo.description) > constraints.max_meta_description_length:
        flags.append(QAFlag(
            flag_type="length",
            severity="error",
            message=f"Meta description exceeds {constraints.max_meta_description_length} characters",
            section="seo.description",
            suggestion=f"Shorten to {constraints.max_meta_description_length} characters or less"
        ))
    
    # Check for banned phrases
    all_text = " ".join([v.content for v in response.variants] + [response.seo.title, response.seo.description, response.seo.h1])
    for phrase in constraints.banned_phrases:
        if phrase.lower() in all_text.lower():
            flags.append(QAFlag(
                flag_type="banned_phrase",
                severity="error",
                message=f"Banned phrase detected: '{phrase}'",
                suggestion="Remove or replace the banned phrase"
            ))
    
    # Check for required keywords
    for keyword in constraints.required_keywords:
        if keyword.lower() not in all_text.lower():
            flags.append(QAFlag(
                flag_type="keyword_coverage",
                severity="warning",
                message=f"Required keyword missing: '{keyword}'",
                suggestion=f"Include '{keyword}' naturally in the copy"
            ))
    
    # Validate hero word count
    hero_variants = [v for v in response.variants if v.section == "hero_h1"]
    for variant in hero_variants:
        word_count = len(variant.content.split())
        if word_count > constraints.max_hero_words:
            flags.append(QAFlag(
                flag_type="length",
                severity="warning",
                message=f"Hero H1 variant '{variant.variant_id}' exceeds {constraints.max_hero_words} words",
                section=variant.section,
                suggestion=f"Reduce to {constraints.max_hero_words} words or less"
            ))
    
    return flags


async def render_html(request: RenderRequest) -> RenderResponse:
    """Generate HTML snippets from selected variants."""
    html_blocks = []
    
    # Find the selected variant
    selected_variant = next((v for v in request.variants if v.variant_id == request.variant_id), None)
    if not selected_variant:
        raise ValueError(f"Variant {request.variant_id} not found")
    
    # Generate HTML blocks based on section type
    if selected_variant.section == "hero_h1":
        html_blocks.append(HTMLBlock(
            section="hero",
            html=f'<h1 class="hero-title">{selected_variant.content}</h1>',
            css=".hero-title { font-size: 2.5rem; font-weight: bold; margin-bottom: 1rem; }"
        ))
    elif selected_variant.section == "cta":
        html_blocks.append(HTMLBlock(
            section="cta",
            html=f'<button class="cta-button" type="submit">{selected_variant.content}</button>',
            css=".cta-button { background-color: #007bff; color: white; padding: 12px 24px; border-radius: 4px; border: none; font-size: 1.1rem; cursor: pointer; }"
        ))
    elif selected_variant.section.startswith("meta_"):
        # Meta tags are handled separately
        pass
    
    # Add SEO metadata
    seo_html = f"""<title>{request.seo.title}</title>
<meta name="description" content="{request.seo.description}">
<meta name="keywords" content="{', '.join(request.seo.keywords)}">"""
    
    html_blocks.append(HTMLBlock(
        section="seo_metadata",
        html=seo_html
    ))
    
    return RenderResponse(
        html_blocks=html_blocks,
        seo_metadata=request.seo
    )

