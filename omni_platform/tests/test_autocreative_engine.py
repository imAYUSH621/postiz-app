"""
test_autocreative_engine.py
===========================
Unit and integration tests for OmniPlatform's 1-Click Omnichannel Content Autopilot.
Verifies product link extraction, Pillow canvas generation (Pins & Carousels),
FFmpeg vertical short-form video synthesis, copy formatting, and Postiz scheduling.
"""

import os
import sys
from pathlib import Path
import pytest
from PIL import Image

# Add engine directory to path
engine_dir = Path(__file__).resolve().parent.parent / "engine"
sys.path.insert(0, str(engine_dir))

from omni_product_link_extractor import OmniProductLinkExtractor
from omni_autocreative_engine import OmniAutocreativeEngine, PIN_WIDTH, PIN_HEIGHT, CAROUSEL_WIDTH, CAROUSEL_HEIGHT
from omni_content_calendar_scheduler import OmniContentCalendarScheduler

@pytest.fixture
def sample_product():
    return {
        "title": "Minimalist Full-Grain Leather Duffle",
        "brand": "Atelier Heritage",
        "price": 149.00,
        "original_price": 199.00,
        "discount_percentage": 25,
        "rating": 4.95,
        "review_count": 1280,
        "source_url": "https://atelierheritage.com/products/duffle",
        "features": [
            "Handcrafted Italian vegetable-tanned leather",
            "Heavy-duty solid brass hardware",
            "Dedicated waterproof shoe compartment",
            "Meets all airline carry-on specifications"
        ],
        "selling_hooks": [
            {
                "hook_headline": "The last weekend duffle bag you'll ever need to buy.",
                "subheadline": "Built for a lifetime of escapes.",
                "cta": "Shop Now"
            }
        ]
    }

def test_product_extractor_mock_fallback():
    """Verify link extractor parses mock URL and generates viral hooks."""
    url = "https://example.com/products/minimalist-watch"
    res = OmniProductLinkExtractor.extract_from_url(url)
    assert res["title"] == "Minimalist Watch"
    assert res["price"] > 0
    assert len(res["selling_hooks"]) >= 3
    assert res["discount_percentage"] > 0
    assert res["platform"] == "shopify"

def test_product_extractor_html_parser():
    """Verify OpenGraph and schema parsing from simulated HTML."""
    html_sample = """
    <html>
      <head>
        <meta property="og:title" content="Artisan Ceramic Coffee Mug" />
        <meta property="og:description" content="Hand-thrown stoneware mug made for morning coffee lovers." />
        <meta property="og:image" content="https://example.com/mug.jpg" />
      </head>
      <body>
        <script type="application/ld+json">
          {"price": 38.50, "priceCurrency": "USD"}
        </script>
      </body>
    </html>
    """
    res = OmniProductLinkExtractor.parse_html_metadata("https://etsy.com/listing/123", html_sample)
    assert res["title"] == "Artisan Ceramic Coffee Mug"
    assert "stoneware mug" in res["description"]
    assert res["price"] == 38.50
    assert res["platform"] == "etsy"
    assert len(res["features"]) >= 3

def test_pinterest_pin_rendering(tmp_path, sample_product):
    """Verify Pinterest 1000x1500 canvas generation with correct dimensions."""
    out_file = str(tmp_path / "test_pin.png")
    OmniAutocreativeEngine.render_pinterest_pin(sample_product, out_file)
    assert os.path.exists(out_file)
    assert os.path.getsize(out_file) > 1000

    with Image.open(out_file) as img:
        assert img.size == (PIN_WIDTH, PIN_HEIGHT)

def test_carousel_rendering(tmp_path, sample_product):
    """Verify 5-slide 1080x1350 carousel and combined PDF generation."""
    out_dir = str(tmp_path / "carousel")
    res = OmniAutocreativeEngine.render_carousel(sample_product, out_dir)
    assert res["slide_count"] == 5
    assert len(res["slide_images"]) == 5
    assert os.path.exists(res["pdf_document"])
    assert os.path.getsize(res["pdf_document"]) > 5000

    # Check slide 1 dimensions
    with Image.open(res["slide_images"][0]) as img:
        assert img.size == (CAROUSEL_WIDTH, CAROUSEL_HEIGHT)

def test_vertical_video_rendering(tmp_path, sample_product):
    """Verify FFmpeg 1080x1920 vertical video generation."""
    out_video = str(tmp_path / "test_reel.mp4")
    # Use 2-second short test for speed
    OmniAutocreativeEngine.render_vertical_video(sample_product, out_video, duration_sec=2)
    assert os.path.exists(out_video)
    assert os.path.getsize(out_video) > 50000 # Valid MP4 stream

def test_omnichannel_copywriting_coverage(sample_product):
    """Verify copy is generated across all 7 supported networks."""
    copy_manifest = OmniAutocreativeEngine.generate_omnichannel_copy(sample_product)
    expected_channels = ["pinterest", "instagram", "tiktok", "youtube_shorts", "linkedin", "facebook", "x_twitter"]
    for ch in expected_channels:
        assert ch in copy_manifest
        assert len(copy_manifest[ch]) > 0

    # Check specific platform details
    assert "board" in copy_manifest["pinterest"]
    assert len(copy_manifest["instagram"]["hashtags"]) >= 10
    assert "sound_hint" in copy_manifest["tiktok"]
    assert "#Shorts" in copy_manifest["youtube_shorts"]["title"]

def test_calendar_scheduler_jitter_and_distribution(sample_product):
    """Verify 7-day calendar planning with organic jittered slots."""
    copy_m = OmniAutocreativeEngine.generate_omnichannel_copy(sample_product)
    assets = {"pin_path": "pin.png", "video_path": "video.mp4"}
    plan = OmniContentCalendarScheduler.generate_calendar_plan(
        product_metadata=sample_product,
        creative_assets=assets,
        copy_manifest=copy_m,
        channels=["pinterest", "instagram", "tiktok", "youtube_shorts", "linkedin"],
        days=7
    )
    assert plan["total_posts"] == 35 # 5 channels * 7 days
    assert plan["days_covered"] == 7

    # Check anti-spam jitter (minutes should vary and not all be 00)
    minutes = [int(p["scheduled_at"].split(":")[1]) for p in plan["schedule"]]
    assert len(set(minutes)) > 10 # Rich variance in minutes

def test_postiz_api_payload_contract():
    """Verify payload structure matches Postiz API specification."""
    post_item = {
        "post_id": "OMNI_001",
        "channel": "instagram",
        "scheduled_at": "2026-10-21T18:42:00Z",
        "media_type": "image",
        "media_path": "/path/to/slide.png",
        "content": "Check this out! #lifestyle",
        "settings": {"instagram": {"comment": "Link in bio!"}}
    }
    payload = OmniContentCalendarScheduler.format_postiz_api_payload(post_item)
    assert payload["content"] == "Check this out! #lifestyle"
    assert payload["scheduledAt"] == "2026-10-21T18:42:00Z"
    assert payload["providers"] == ["instagram"]
    assert payload["media"][0]["url"] == "/path/to/slide.png"
    assert payload["isDraft"] is False

def test_simulation_dispatch_invariants(sample_product):
    """Verify INV-3 compliance: simulation mode produces mock ledger with HTTP 201."""
    copy_m = OmniAutocreativeEngine.generate_omnichannel_copy(sample_product)
    plan = OmniContentCalendarScheduler.generate_calendar_plan(
        product_metadata=sample_product,
        creative_assets={"pin_path": "pin.png"},
        copy_manifest=copy_m,
        channels=["pinterest", "instagram"],
        days=3
    )
    sim_res = OmniContentCalendarScheduler.dispatch_to_postiz(plan, live=False)
    assert sim_res["success"] is True
    assert sim_res["mode"] == "SIMULATION"
    assert sim_res["total_scheduled"] == 6
    assert all(d["http_code"] == 201 for d in sim_res["dispatched_ledger"])
