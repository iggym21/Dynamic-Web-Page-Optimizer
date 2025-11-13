"""
Demo mode for testing without OpenAI API calls.
Returns mock data that matches the expected schema.
"""
from schemas import (
    OptimizationRequest, OptimizationResponse, Variant, ABTest, SEO, 
    QAFlag, Analysis
)


def generate_demo_response(request: OptimizationRequest) -> OptimizationResponse:
    """Generate a demo response for testing without API calls."""
    
    # Create demo analysis
    analysis = Analysis(
        current_strengths=[
            "Clear value proposition in hero headline",
            "Strong call-to-action with action-oriented language"
        ],
        current_weaknesses=[
            f"Bounce rate of {request.analytics_snapshot.bounce_rate}% suggests copy may not resonate with {request.analytics_snapshot.audience_segment} audience",
            "Meta description could be more compelling",
            "Hero headline may benefit from more specific benefits"
        ],
        kpi_insights=(
            f"Current CVR of {request.analytics_snapshot.cvr}% with {request.analytics_snapshot.ctr}% CTR suggests "
            f"there's room for improvement. The {request.analytics_snapshot.bounce_rate}% bounce rate indicates "
            f"visitors from {request.analytics_snapshot.traffic_source} may not be finding what they expect. "
            f"Average time on page of {request.analytics_snapshot.time_on_page}s is reasonable but could be improved."
        ),
        optimization_opportunities=[
            "Test more benefit-focused hero headlines",
            "Add social proof elements to build trust",
            "Optimize CTA with urgency or value-driven language",
            "Improve meta description to better match search intent"
        ]
    )
    
    # Create demo variants
    variants = [
        Variant(
            variant_id="hero_h1_v1",
            section="hero_h1",
            content=f"{request.current_copy.hero_h1} - {request.persona.primary_benefit}",
            persuasion_lever="benefit_focused",
            hypothesis=f"Adding the primary benefit '{request.persona.primary_benefit}' will better align with {request.persona.name} expectations and reduce bounce rate",
            expected_impact=f"+{request.target_improvement} {request.target_kpi}",
            risk_level="low"
        ),
        Variant(
            variant_id="hero_h1_v2",
            section="hero_h1",
            content=f"Join 10,000+ {request.persona.name}s Using Our Platform",
            persuasion_lever="social_proof",
            hypothesis="Social proof in the headline will increase trust and conversion for new visitors",
            expected_impact=f"+{request.target_improvement} {request.target_kpi}",
            risk_level="low"
        ),
        Variant(
            variant_id="cta_v1",
            section="cta",
            content=f"Start Free Trial - {request.persona.primary_benefit}",
            persuasion_lever="value_proposition",
            hypothesis="Adding the primary benefit to CTA will clarify value and increase clicks",
            expected_impact=f"+{request.target_improvement} {request.target_kpi}",
            risk_level="low"
        ),
        Variant(
            variant_id="cta_v2",
            section="cta",
            content="Get Started - No Credit Card Required",
            persuasion_lever="objection_handling",
            hypothesis="Addressing payment concerns will reduce friction and increase conversions",
            expected_impact=f"+{request.target_improvement} {request.target_kpi}",
            risk_level="low"
        ),
        Variant(
            variant_id="meta_title_v1",
            section="meta_title",
            content=request.current_copy.meta_title[:55] + " | Free Trial",
            persuasion_lever="urgency",
            hypothesis="Adding 'Free Trial' to meta title will improve CTR from search results",
            expected_impact=f"+{request.target_improvement} CTR",
            risk_level="low"
        )
    ]
    
    # Create demo A/B tests
    ab_tests = [
        ABTest(
            test_id="test_hero_benefit_vs_social_proof",
            name="Hero H1: Benefit-Focused vs Social Proof",
            hypothesis=f"Hero headlines emphasizing '{request.persona.primary_benefit}' will outperform social proof headlines for {request.analytics_snapshot.audience_segment} audience",
            primary_metric=request.target_kpi,
            secondary_metrics=["CTR", "bounce_rate", "time_on_page"],
            variants=["hero_h1_v1", "hero_h1_v2"],
            sample_size_guidance=f"Minimum {max(1000, request.analytics_snapshot.sample_size)} visitors per variant for 80% statistical power",
            duration_guidance="Run for 2-4 weeks or until statistical significance is reached",
            success_criteria=f"Variant with {request.target_improvement} improvement in {request.target_kpi} with 95% confidence"
        ),
        ABTest(
            test_id="test_cta_value_vs_objection",
            name="CTA: Value Proposition vs Objection Handling",
            hypothesis=f"CTAs that address common objections will convert better than value-focused CTAs for {request.analytics_snapshot.traffic_source} traffic",
            primary_metric=request.target_kpi,
            secondary_metrics=["CTR", "bounce_rate"],
            variants=["cta_v1", "cta_v2"],
            sample_size_guidance=f"Minimum {max(1000, request.analytics_snapshot.sample_size)} visitors per variant",
            duration_guidance="Run for 2-3 weeks",
            success_criteria=f"Variant with {request.target_improvement} improvement in {request.target_kpi}"
        )
    ]
    
    # Create demo SEO
    seo = SEO(
        title=request.current_copy.meta_title[:60],
        description=request.current_copy.meta_description[:155],
        keywords=["business", "platform", "productivity", "automation"],
        h1=request.current_copy.hero_h1,
        h2s=request.current_copy.subheads if request.current_copy.subheads else ["Why Choose Us", "How It Works"]
    )
    
    # Create demo QA flags
    qa_flags = []
    if len(seo.title) > 60:
        qa_flags.append(QAFlag(
            flag_type="length",
            severity="warning",
            message="Meta title is close to character limit",
            section="seo.title"
        ))
    
    # Risk assessment
    risk_assessment = (
        f"Low risk optimization focused on copy-only changes. All variants maintain brand voice "
        f"({request.persona.brand_voice}) and address {request.persona.name} needs. "
        f"Recommended to start with hero and CTA tests before testing meta tags."
    )
    
    return OptimizationResponse(
        analysis=analysis,
        variants=variants,
        ab_tests=ab_tests,
        seo=seo,
        qa_flags=qa_flags,
        risk_assessment=risk_assessment
    )

