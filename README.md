# Dynamic Web Page Optimizer

A Python service that ingests conversion data and current copy, then returns platform-ready variants plus A/B test hypotheses and on-page metadata using structured outputs and guardrails for character limits and brand tone.

## Features

- **Data-Driven Analysis**: Analyzes current copy performance against conversion metrics (CTR, CVR, bounce rate, time on page)
- **Structured Outputs**: Returns validated JSON via OpenAI's structured outputs API for consistent, parseable responses
- **Copy Variants**: Generates multiple testable variants per section with different persuasion levers
- **A/B Test Design**: Auto-generates A/B test hypotheses with success criteria and sample size guidance
- **SEO Optimization**: Ensures meta titles (≤60 chars), descriptions (≤155 chars), and keyword alignment
- **QA Guardrails**: Validates content for compliance, readability, banned phrases, and character limits
- **HTML Rendering**: Produces sanitized HTML snippets ready for CMS insertion

## Architecture

```
┌─────────────┐
│   FastAPI   │
│   Service   │
└──────┬──────┘
       │
       ├── POST /optimize ──→ OpenAI API (Structured Outputs)
       │                      ↓
       │                   Analysis + Variants + AB Tests + SEO
       │
       ├── POST /render ────→ HTML Snippets
       │
       └── GET /ui ─────────→ Review UI with Diff Highlighting
```

## Setup

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**

   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   # Optional: Set DEMO_MODE=true to test without API calls
   ```

   **Note**: If you see quota errors, see [QUOTA_FIX.md](QUOTA_FIX.md) for solutions.

3. **Run the service:**

   ```bash
   python main.py
   # Or with uvicorn directly:
   uvicorn main:app --reload
   ```

4. **Access the UI:**
   - Open http://localhost:8000/ui in your browser
   - Or use the API directly at http://localhost:8000/docs

## API Endpoints

### POST /optimize

Generate optimized copy variants with A/B test hypotheses.

**Request Body:**

```json
{
  "current_copy": {
    "hero_h1": "Transform Your Business Today",
    "hero_h2": "Join thousands of successful companies",
    "subheads": [],
    "bullets": [],
    "cta_text": "Get Started Free",
    "meta_title": "Business Transformation Platform",
    "meta_description": "Transform your business with our platform. Join thousands of successful companies."
  },
  "analytics_snapshot": {
    "ctr": 2.5,
    "cvr": 3.2,
    "bounce_rate": 45.0,
    "time_on_page": 120.0,
    "audience_segment": "paid_social",
    "traffic_source": "facebook_ads",
    "sample_size": 1000
  },
  "persona": {
    "name": "Tech-Savvy Professional",
    "primary_benefit": "Save time and increase productivity",
    "top_objections": [],
    "differentiators": [],
    "brand_voice": "professional yet friendly"
  },
  "target_kpi": "CVR",
  "target_improvement": "+10%"
}
```

**Response:**

```json
{
  "analysis": {
    "current_strengths": [...],
    "current_weaknesses": [...],
    "kpi_insights": "...",
    "optimization_opportunities": [...]
  },
  "variants": [
    {
      "variant_id": "hero_h1_v1",
      "section": "hero_h1",
      "content": "...",
      "persuasion_lever": "social_proof",
      "hypothesis": "...",
      "expected_impact": "+10% CVR",
      "risk_level": "low"
    }
  ],
  "ab_tests": [...],
  "seo": {
    "title": "...",
    "description": "...",
    "keywords": [...],
    "h1": "...",
    "h2s": [...]
  },
  "qa_flags": [...],
  "risk_assessment": "..."
}
```

### POST /render

Generate HTML snippets from selected variants.

**Request Body:**

```json
{
  "variant_id": "hero_h1_v1",
  "variants": [...],
  "seo": {...}
}
```

**Response:**

```json
{
  "html_blocks": [
    {
      "section": "hero",
      "html": "<h1 class=\"hero-title\">...</h1>",
      "css": ".hero-title { ... }"
    }
  ],
  "seo_metadata": {...}
}
```

## Structured Outputs

The service uses OpenAI's structured outputs (JSON schema mode) to ensure:

- **Consistent JSON structure** - No brittle parsing needed
- **Required field validation** - All fields present and correct
- **Length constraints** - Meta titles ≤60 chars, descriptions ≤155 chars
- **Type safety** - Validated via Pydantic models

## Guardrails & QA

The service automatically validates:

- ✅ Character limits (meta title, description, hero word count)
- ✅ Banned phrases detection
- ✅ Required keywords coverage
- ✅ SEO best practices (unique H1, keyword alignment)
- ✅ Risk assessment (claims, compliance, readability)

## Workflow

1. **Analyze** → Current copy performance vs. analytics
2. **Propose** → Multiple variants with different persuasion levers
3. **Test** → A/B test hypotheses with success criteria
4. **Export** → HTML snippets for CMS or feature flag system

## Example Use Cases

- **Landing Page Optimization**: Generate hero, CTA, and meta variants for paid traffic
- **Product Page Testing**: Create feature-focused variants for different audience segments
- **SEO + Conversion Balance**: Ensure variants maintain keyword coverage while improving conversion
- **Multi-Arm Testing**: Generate segment-specific variants for personalization

## Enhancements (Future)

- [ ] Personalization: Segment-specific variants (paid vs. organic, first-visit vs. returning)
- [ ] Automation: Nightly jobs to re-optimize underperforming pages
- [ ] Integration: Direct export to experimentation platforms (Optimizely, VWO, etc.)
- [ ] Learning Loop: Track winning patterns to refine prompts

## License

MIT
