"""
FastAPI service for CRO copy optimization with structured outputs.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import os
from schemas import OptimizationRequest, OptimizationResponse, RenderRequest, RenderResponse
from services import optimize_copy, render_html

app = FastAPI(
    title="Dynamic Web Page Optimizer",
    description="CRO copy optimization service with structured outputs and A/B test generation",
    version="1.0.0"
)

# CORS middleware for UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API documentation."""
    return {
        "service": "Dynamic Web Page Optimizer",
        "version": "1.0.0",
        "endpoints": {
            "/optimize": "POST - Generate copy variants and A/B test hypotheses",
            "/render": "POST - Generate HTML snippets from variants",
            "/ui": "GET - Review UI for variants",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/optimize", response_model=OptimizationResponse)
async def optimize(request: OptimizationRequest):
    """
    Generate optimized copy variants with A/B test hypotheses.
    
    - **current_copy**: Current page copy sections
    - **analytics_snapshot**: Conversion metrics and traffic context
    - **persona**: Target persona details
    - **constraints**: Content constraints and guardrails
    - **target_kpi**: Primary KPI to improve (default: "CVR")
    - **target_improvement**: Target improvement (default: "10%")
    
    Returns structured JSON with:
    - Analysis of current copy
    - Multiple copy variants per section
    - A/B test hypotheses with success criteria
    - SEO-optimized metadata
    - QA flags for risks and compliance
    """
    try:
        response = await optimize_copy(request)
        return response
    except Exception as e:
        error_msg = str(e)
        # Provide more helpful error messages
        if "quota" in error_msg.lower() or "insufficient" in error_msg.lower():
            status_code = 402  # Payment Required
        elif "rate limit" in error_msg.lower():
            status_code = 429  # Too Many Requests
        else:
            status_code = 500
        raise HTTPException(status_code=status_code, detail=error_msg)


@app.post("/render", response_model=RenderResponse)
async def render(request: RenderRequest):
    """
    Generate HTML snippets from selected variants.
    
    - **variant_id**: ID of the variant to render
    - **variants**: List of all variants (must include the selected one)
    - **seo**: SEO metadata to include
    
    Returns sanitized HTML blocks ready for CMS insertion.
    """
    try:
        response = await render_html(request)
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ui", response_class=HTMLResponse)
async def ui():
    """Review UI for variants with diff highlighting."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>CRO Copy Optimizer - Review UI</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: #f5f5f5;
                padding: 20px;
                line-height: 1.6;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
            }
            .subtitle {
                color: #666;
                margin-bottom: 30px;
            }
            .section {
                margin-bottom: 40px;
                padding: 20px;
                background: #fafafa;
                border-radius: 6px;
                border-left: 4px solid #007bff;
            }
            .section h2 {
                color: #007bff;
                margin-bottom: 15px;
            }
            .form-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 5px;
                font-weight: 600;
                color: #333;
            }
            input, textarea, select {
                width: 100%;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
                font-size: 14px;
            }
            textarea {
                min-height: 80px;
                resize: vertical;
            }
            button {
                background: #007bff;
                color: white;
                padding: 12px 24px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-size: 16px;
                font-weight: 600;
            }
            button:hover {
                background: #0056b3;
            }
            button:disabled {
                background: #ccc;
                cursor: not-allowed;
            }
            .results {
                margin-top: 30px;
                display: none;
            }
            .variant {
                background: white;
                padding: 15px;
                margin-bottom: 15px;
                border-radius: 4px;
                border: 1px solid #ddd;
            }
            .variant-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 10px;
            }
            .variant-id {
                font-weight: 600;
                color: #007bff;
            }
            .persuasion-lever {
                background: #e7f3ff;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 12px;
                color: #0056b3;
            }
            .hypothesis {
                color: #666;
                font-style: italic;
                margin-top: 10px;
                padding: 10px;
                background: #f9f9f9;
                border-left: 3px solid #28a745;
            }
            .qa-flag {
                padding: 10px;
                margin: 5px 0;
                border-radius: 4px;
                border-left: 4px solid;
            }
            .qa-flag.error {
                background: #ffe6e6;
                border-color: #dc3545;
            }
            .qa-flag.warning {
                background: #fff3cd;
                border-color: #ffc107;
            }
            .qa-flag.info {
                background: #d1ecf1;
                border-color: #17a2b8;
            }
            .char-count {
                font-size: 12px;
                color: #666;
                margin-top: 5px;
            }
            .char-count.warning {
                color: #ffc107;
            }
            .char-count.error {
                color: #dc3545;
            }
            .loading {
                display: none;
                text-align: center;
                padding: 20px;
            }
            .spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #007bff;
                border-radius: 50%;
                width: 40px;
                height: 40px;
                animation: spin 1s linear infinite;
                margin: 0 auto;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎯 CRO Copy Optimizer</h1>
            <p class="subtitle">Generate data-driven copy variants and A/B test hypotheses</p>
            
            <form id="optimizeForm">
                <div class="section">
                    <h2>Current Copy</h2>
                    <div class="form-group">
                        <label>Hero H1 *</label>
                        <input type="text" id="hero_h1" required placeholder="Main headline">
                    </div>
                    <div class="form-group">
                        <label>Hero H2</label>
                        <input type="text" id="hero_h2" placeholder="Subheadline">
                    </div>
                    <div class="form-group">
                        <label>CTA Text *</label>
                        <input type="text" id="cta_text" required placeholder="Call-to-action button text">
                    </div>
                    <div class="form-group">
                        <label>Meta Title *</label>
                        <input type="text" id="meta_title" required placeholder="SEO title (max 60 chars)">
                        <div class="char-count" id="meta_title_count">0 / 60</div>
                    </div>
                    <div class="form-group">
                        <label>Meta Description *</label>
                        <textarea id="meta_description" required placeholder="SEO description (max 155 chars)"></textarea>
                        <div class="char-count" id="meta_description_count">0 / 155</div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>Analytics Snapshot</h2>
                    <div class="form-group">
                        <label>CTR (%) *</label>
                        <input type="number" id="ctr" required step="0.1" min="0" max="100" placeholder="2.5">
                    </div>
                    <div class="form-group">
                        <label>CVR (%) *</label>
                        <input type="number" id="cvr" required step="0.1" min="0" max="100" placeholder="3.2">
                    </div>
                    <div class="form-group">
                        <label>Bounce Rate (%) *</label>
                        <input type="number" id="bounce_rate" required step="0.1" min="0" max="100" placeholder="45.0">
                    </div>
                    <div class="form-group">
                        <label>Time on Page (seconds) *</label>
                        <input type="number" id="time_on_page" required step="0.1" min="0" placeholder="120">
                    </div>
                    <div class="form-group">
                        <label>Audience Segment *</label>
                        <input type="text" id="audience_segment" required placeholder="e.g., paid_social, organic_search">
                    </div>
                    <div class="form-group">
                        <label>Traffic Source *</label>
                        <input type="text" id="traffic_source" required placeholder="e.g., google_ads, facebook">
                    </div>
                    <div class="form-group">
                        <label>Sample Size *</label>
                        <input type="number" id="sample_size" required min="1" placeholder="1000">
                    </div>
                </div>
                
                <div class="section">
                    <h2>Target Persona</h2>
                    <div class="form-group">
                        <label>Persona Name *</label>
                        <input type="text" id="persona_name" required placeholder="e.g., Tech-Savvy Professional">
                    </div>
                    <div class="form-group">
                        <label>Primary Benefit *</label>
                        <textarea id="primary_benefit" required placeholder="Main value proposition"></textarea>
                    </div>
                    <div class="form-group">
                        <label>Brand Voice *</label>
                        <input type="text" id="brand_voice" required placeholder="e.g., professional yet friendly">
                    </div>
                </div>
                
                <div class="section">
                    <h2>Target & Constraints</h2>
                    <div class="form-group">
                        <label>Target KPI</label>
                        <select id="target_kpi">
                            <option value="CVR">Conversion Rate (CVR)</option>
                            <option value="CTR">Click-Through Rate (CTR)</option>
                            <option value="bounce_rate">Bounce Rate</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Target Improvement</label>
                        <input type="text" id="target_improvement" value="10%" placeholder="e.g., +10% CVR">
                    </div>
                </div>
                
                <button type="submit">Generate Variants</button>
            </form>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <p>Generating optimized variants...</p>
            </div>
            
            <div class="results" id="results">
                <div class="section">
                    <h2>Analysis</h2>
                    <div id="analysis"></div>
                </div>
                
                <div class="section">
                    <h2>Variants</h2>
                    <div id="variants"></div>
                </div>
                
                <div class="section">
                    <h2>A/B Test Hypotheses</h2>
                    <div id="ab_tests"></div>
                </div>
                
                <div class="section">
                    <h2>SEO Metadata</h2>
                    <div id="seo"></div>
                </div>
                
                <div class="section">
                    <h2>QA Flags</h2>
                    <div id="qa_flags"></div>
                </div>
            </div>
        </div>
        
        <script>
            // Character counters
            document.getElementById('meta_title').addEventListener('input', function() {
                const count = this.value.length;
                const counter = document.getElementById('meta_title_count');
                counter.textContent = count + ' / 60';
                counter.className = 'char-count' + (count > 60 ? ' error' : count > 50 ? ' warning' : '');
            });
            
            document.getElementById('meta_description').addEventListener('input', function() {
                const count = this.value.length;
                const counter = document.getElementById('meta_description_count');
                counter.textContent = count + ' / 155';
                counter.className = 'char-count' + (count > 155 ? ' error' : count > 140 ? ' warning' : '');
            });
            
            // Form submission
            document.getElementById('optimizeForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const loading = document.getElementById('loading');
                const results = document.getElementById('results');
                const form = this;
                
                loading.style.display = 'block';
                results.style.display = 'none';
                form.querySelector('button').disabled = true;
                
                const payload = {
                    current_copy: {
                        hero_h1: document.getElementById('hero_h1').value,
                        hero_h2: document.getElementById('hero_h2').value || null,
                        subheads: [],
                        bullets: [],
                        cta_text: document.getElementById('cta_text').value,
                        meta_title: document.getElementById('meta_title').value,
                        meta_description: document.getElementById('meta_description').value
                    },
                    analytics_snapshot: {
                        ctr: parseFloat(document.getElementById('ctr').value),
                        cvr: parseFloat(document.getElementById('cvr').value),
                        bounce_rate: parseFloat(document.getElementById('bounce_rate').value),
                        time_on_page: parseFloat(document.getElementById('time_on_page').value),
                        audience_segment: document.getElementById('audience_segment').value,
                        traffic_source: document.getElementById('traffic_source').value,
                        sample_size: parseInt(document.getElementById('sample_size').value)
                    },
                    persona: {
                        name: document.getElementById('persona_name').value,
                        primary_benefit: document.getElementById('primary_benefit').value,
                        top_objections: [],
                        differentiators: [],
                        brand_voice: document.getElementById('brand_voice').value
                    },
                    target_kpi: document.getElementById('target_kpi').value,
                    target_improvement: document.getElementById('target_improvement').value
                };
                
                try {
                    const response = await fetch('/optimize', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify(payload)
                    });
                    
                    if (!response.ok) {
                        throw new Error('Optimization failed: ' + await response.text());
                    }
                    
                    const data = await response.json();
                    
                    // Display results
                    displayResults(data);
                    results.style.display = 'block';
                    
                } catch (error) {
                    alert('Error: ' + error.message);
                } finally {
                    loading.style.display = 'none';
                    form.querySelector('button').disabled = false;
                }
            });
            
            function displayResults(data) {
                // Analysis
                const analysisDiv = document.getElementById('analysis');
                analysisDiv.innerHTML = `
                    <h3>KPI Insights</h3>
                    <p>${data.analysis.kpi_insights}</p>
                    <h3 style="margin-top: 15px;">Strengths</h3>
                    <ul>${data.analysis.current_strengths.map(s => '<li>' + s + '</li>').join('')}</ul>
                    <h3 style="margin-top: 15px;">Weaknesses</h3>
                    <ul>${data.analysis.current_weaknesses.map(w => '<li>' + w + '</li>').join('')}</ul>
                `;
                
                // Variants
                const variantsDiv = document.getElementById('variants');
                variantsDiv.innerHTML = data.variants.map(v => `
                    <div class="variant">
                        <div class="variant-header">
                            <span class="variant-id">${v.variant_id}</span>
                            <span class="persuasion-lever">${v.persuasion_lever}</span>
                        </div>
                        <p><strong>${v.section}:</strong> ${v.content}</p>
                        <div class="hypothesis">
                            <strong>Hypothesis:</strong> ${v.hypothesis}<br>
                            <strong>Expected Impact:</strong> ${v.expected_impact}
                        </div>
                    </div>
                `).join('');
                
                // A/B Tests
                const abTestsDiv = document.getElementById('ab_tests');
                abTestsDiv.innerHTML = data.ab_tests.map(t => `
                    <div class="variant">
                        <h3>${t.name}</h3>
                        <p><strong>Hypothesis:</strong> ${t.hypothesis}</p>
                        <p><strong>Primary Metric:</strong> ${t.primary_metric}</p>
                        <p><strong>Sample Size:</strong> ${t.sample_size_guidance}</p>
                        <p><strong>Duration:</strong> ${t.duration_guidance}</p>
                        <p><strong>Success Criteria:</strong> ${t.success_criteria}</p>
                    </div>
                `).join('');
                
                // SEO
                const seoDiv = document.getElementById('seo');
                seoDiv.innerHTML = `
                    <p><strong>Title:</strong> ${data.seo.title} (${data.seo.title.length} chars)</p>
                    <p><strong>Description:</strong> ${data.seo.description} (${data.seo.description.length} chars)</p>
                    <p><strong>H1:</strong> ${data.seo.h1}</p>
                    <p><strong>Keywords:</strong> ${data.seo.keywords.join(', ')}</p>
                `;
                
                // QA Flags
                const qaFlagsDiv = document.getElementById('qa_flags');
                if (data.qa_flags.length === 0) {
                    qaFlagsDiv.innerHTML = '<p style="color: #28a745;">✓ No issues detected</p>';
                } else {
                    qaFlagsDiv.innerHTML = data.qa_flags.map(flag => `
                        <div class="qa-flag ${flag.severity}">
                            <strong>${flag.flag_type}</strong> (${flag.severity})<br>
                            ${flag.message}
                            ${flag.suggestion ? '<br><em>Suggest: ' + flag.suggestion + '</em>' : ''}
                        </div>
                    `).join('');
                }
            }
        </script>
    </body>
    </html>
    """
    return html_content


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

