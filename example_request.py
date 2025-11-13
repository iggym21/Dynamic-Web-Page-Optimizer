"""
Example script to test the optimization service.
Run this after starting the FastAPI server.
"""
import requests
import json

# Example request payload
payload = {
    "current_copy": {
        "hero_h1": "Transform Your Business Today",
        "hero_h2": "Join thousands of successful companies",
        "subheads": [],
        "bullets": [],
        "cta_text": "Get Started Free",
        "meta_title": "Business Transformation Platform - Start Free",
        "meta_description": "Transform your business with our platform. Join thousands of successful companies. Start your free trial today."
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
        "primary_benefit": "Save time and increase productivity with automation",
        "top_objections": [
            "Too expensive",
            "Worried about implementation complexity"
        ],
        "differentiators": [
            "No-code setup",
            "24/7 support",
            "30-day money-back guarantee"
        ],
        "brand_voice": "professional yet friendly"
    },
    "constraints": {
        "max_meta_title_length": 60,
        "max_meta_description_length": 155,
        "max_hero_words": 12,
        "brand_tone": "balanced",
        "risk_level": "low",
        "banned_phrases": [],
        "required_keywords": ["business", "platform"]
    },
    "target_kpi": "CVR",
    "target_improvement": "+10%"
}

def test_optimize():
    """Test the /optimize endpoint."""
    print("Testing /optimize endpoint...")
    response = requests.post(
        "http://localhost:8000/optimize",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        data = response.json()
        print("\n✅ Optimization successful!")
        print(f"\n📊 Analysis:")
        print(f"   KPI Insights: {data['analysis']['kpi_insights'][:100]}...")
        print(f"\n🎯 Variants Generated: {len(data['variants'])}")
        for variant in data['variants'][:3]:  # Show first 3
            print(f"   - {variant['variant_id']}: {variant['content'][:50]}...")
        print(f"\n🧪 A/B Tests: {len(data['ab_tests'])}")
        for test in data['ab_tests']:
            print(f"   - {test['name']}")
        print(f"\n🔍 QA Flags: {len(data['qa_flags'])}")
        if data['qa_flags']:
            for flag in data['qa_flags']:
                print(f"   - [{flag['severity']}] {flag['message']}")
        print(f"\n📝 SEO Title: {data['seo']['title']} ({len(data['seo']['title'])} chars)")
        print(f"📝 SEO Description: {data['seo']['description'][:60]}... ({len(data['seo']['description'])} chars)")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    try:
        test_optimize()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to server. Make sure the FastAPI server is running:")
        print("   python main.py")
        print("   or")
        print("   uvicorn main:app --reload")

