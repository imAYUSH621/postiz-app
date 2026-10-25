"""
test_faceless_video_engine.py
=============================
Unit tests for OmniFacelessVideoEngine, ContentDeduplicationEngine, and ViralQualityGate.
Verifies:
1. Full 360° Option Matrix: 9 niches, 11 voices (cloud + zero-cost), 8 art styles, 6 caption styles, 8 languages.
2. Anti-Repetition Deduplication Engine: SHA256 hashing and Jaccard similarity thresholding.
3. Adversarial Viral Quality Gate: 3-second hook evaluation, cliche bans, loop continuity.
4. 1080x1920 Vertical Video Rendering & 30-Day Postiz Daily Series Scheduling with Anti-Spam Jitter.
"""

import os
import sys
from pathlib import Path
import pytest

# Add engine directory to path
engine_dir = Path(__file__).resolve().parent.parent / "engine"
sys.path.insert(0, str(engine_dir))

from omni_faceless_video_engine import (
    OmniFacelessVideoEngine,
    ContentDeduplicationEngine,
    ViralQualityGate,
    NICHES,
    VOICE_MAP,
    ART_STYLES,
    CAPTION_STYLES,
    LANGUAGES,
    VIDEO_WIDTH,
    VIDEO_HEIGHT
)

def test_all_9_niches_coverage():
    """Verify all 9 curated niches are populated with story banks and default assets."""
    expected_niches = [
        "scary_stories",
        "history",
        "greek_mythology",
        "motivation",
        "philosophy_stoicism",
        "true_crime",
        "space_cosmos",
        "billionaire_psychology",
        "bizarre_curiosities"
    ]
    for n in expected_niches:
        assert n in NICHES
        assert len(NICHES[n]["story_bank"]) > 0
        assert "default_music" in NICHES[n]
        assert "default_art" in NICHES[n]
        assert "title" in NICHES[n]

def test_voice_catalog_cloud_and_free():
    """Verify both Cloud ElevenLabs (Liam, Hope, etc.) and Zero-Cost Free providers (Kokoro, Edge)."""
    assert "liam" in VOICE_MAP
    assert VOICE_MAP["liam"]["eleven_id"] == "TX3LPaxmHKxFdv7VOQHJ"
    assert VOICE_MAP["liam"]["provider"] == "elevenlabs"

    # Zero-Cost Offline Models
    assert "kokoro_adam" in VOICE_MAP
    assert VOICE_MAP["kokoro_adam"]["provider"] == "kokoro_offline"
    assert "kokoro_bella" in VOICE_MAP

    # Edge-TTS Multilingual
    assert "edge_guy" in VOICE_MAP
    assert VOICE_MAP["edge_guy"]["provider"] == "edge_tts"
    assert "edge_madhur_hi" in VOICE_MAP
    assert "edge_alvaro_es" in VOICE_MAP

def test_art_styles_and_captions_catalog():
    """Verify all 8 art styles and 6 caption styles have complete styling contracts."""
    expected_art = [
        "dark_cinematic", "ghibli_watercolor", "pixel_art", "comic_book",
        "oil_painting", "anime_shonen", "hyperrealistic_3d", "claymation_3d"
    ]
    for art in expected_art:
        assert art in ART_STYLES
        assert "label" in ART_STYLES[art]
        assert "prompt_suffix" in ART_STYLES[art]

    expected_caps = [
        "karaoke_gold", "red_highlight", "bold_stroke", "sleek_cyan", "beast_green", "minimalist_white"
    ]
    for cap in expected_caps:
        assert cap in CAPTION_STYLES
        assert CAPTION_STYLES[cap]["accent"].startswith("#")
        assert CAPTION_STYLES[cap]["font_size"] >= 40
        assert "stroke_w" in CAPTION_STYLES[cap]

def test_languages_coverage():
    """Verify all 8 international target languages are defined."""
    expected_langs = ["english", "hindi", "spanish", "french", "german", "japanese", "portuguese", "arabic"]
    for lang in expected_langs:
        assert lang in LANGUAGES
        assert "code" in LANGUAGES[lang]
        assert "flag" in LANGUAGES[lang]

def test_faceless_script_generation_with_quality_audit():
    """Verify 6-beat viral narration script structure and quality gate passing."""
    script = OmniFacelessVideoEngine.generate_series_script("space_cosmos")
    assert script["niche"] == "space_cosmos"
    assert len(script["beats"]) == 6
    beat_types = [b["type"] for b in script["beats"]]
    assert beat_types == ["HOOK", "SETUP", "TENSION", "REVEAL", "TWIST", "LOOP"]
    assert 50 <= script["total_duration_s"] <= 75

    # Check that script passed the automated ViralQualityGate
    audit = script["quality_audit"]
    assert audit["passed"] is True
    assert audit["retention_score"] >= 80
    assert audit["hook_length_words"] <= 18

def test_deduplication_engine_anti_repetition():
    """Verify deduplication ledger detects identical and highly similar scripts."""
    ContentDeduplicationEngine.clear_ledger()

    hook = "In 1974, a radio tower in Alaska broadcast a 14-second message that wasn't human."
    # 1. First check: should not be duplicate
    is_dup, sim, _ = ContentDeduplicationEngine.check_duplicate("Haunted Realities", hook)
    assert is_dup is False

    # 2. Record it in ledger
    ContentDeduplicationEngine.record_content(
        niche="scary_stories",
        series_name="Haunted Realities",
        topic="Alaska Tower",
        hook=hook,
        beats=[]
    )

    # 3. Second check with exact hook: must trigger duplicate
    is_dup2, sim2, matched = ContentDeduplicationEngine.check_duplicate("Haunted Realities", hook)
    assert is_dup2 is True
    assert sim2 >= 0.99
    assert matched is not None

    # 4. Check with slightly modified duplicate hook (>35% token overlap): must also flag
    similar_hook = "In 1974, a radio tower in Alaska broadcast a message that was not human."
    is_dup3, sim3, _ = ContentDeduplicationEngine.check_duplicate("Haunted Realities", similar_hook, threshold=0.35)
    assert is_dup3 is True
    assert sim3 > 0.35

def test_viral_quality_gate_adversarial_penalties():
    """Verify ViralQualityGate penalizes low-effort cliches and verbose hooks."""
    # Bad script with banned cliche
    bad_script = {
        "beats": [
            {"type": "HOOK", "narration": "Did you know that today we will discuss the mystery of space?"},
            {"type": "SETUP", "narration": "Setup line here."},
            {"type": "LOOP", "narration": "That is the story."}
        ]
    }
    audit = ViralQualityGate.evaluate_script(bad_script)
    assert audit["passed"] is False
    assert audit["retention_score"] < 80
    assert any("cliche" in r.lower() for r in audit["reasons"])

    # Overly verbose hook (>18 words)
    verbose_script = {
        "beats": [
            {"type": "HOOK", "narration": "This is an extremely long-winded and unnecessarily detailed opening sentence designed to see if the engine catches hooks that are way too long to hook a viewer on TikTok."},
            {"type": "SETUP", "narration": "Setup line."},
            {"type": "TENSION", "narration": "Tension line."},
            {"type": "LOOP", "narration": "Loop line."}
        ]
    }
    audit_verbose = ViralQualityGate.evaluate_script(verbose_script)
    assert audit_verbose["passed"] is False
    assert any("verbose" in r.lower() for r in audit_verbose["reasons"])

def test_faceless_short_rendering(tmp_path):
    """Verify 1080x1920 MP4 vertical video generation with zero-cost provider active."""
    script = OmniFacelessVideoEngine.generate_series_script("scary_stories")
    out_video = str(tmp_path / "faceless_render_test.mp4")
    
    res = OmniFacelessVideoEngine.render_faceless_short(
        script,
        out_video,
        voice_id="kokoro_adam",
        art_style="dark_cinematic",
        caption_style_name="karaoke_gold",
        duration_sec=2,
        use_zero_cost_provider=True
    )
    assert os.path.exists(out_video)
    assert res["resolution"] == f"{VIDEO_WIDTH}x{VIDEO_HEIGHT}"
    assert res["file_size_bytes"] > 20000
    assert res["zero_cost_pipeline_active"] is True
    assert res["voice_used"]["provider"] == "kokoro_offline"

def test_daily_series_scheduling():
    """Verify 30-day automated posting calendar for Postiz at 09:00 PM with jitter."""
    script = OmniFacelessVideoEngine.generate_series_script("history")
    cal = OmniFacelessVideoEngine.schedule_daily_series(
        series_info=script,
        video_path="/path/to/ep.mp4",
        publish_time_local="21:00",
        channels=["tiktok", "youtube_shorts", "instagram"],
        days=30
    )
    assert cal["total_episodes_scheduled"] == 30
    assert cal["daily_publish_time"] == "21:00"
    assert len(cal["posts"]) == 30
    
    # Check that scheduled slots stay in hour 21 with anti-spam jitter
    for p in cal["posts"]:
        time_part = p["scheduled_at"].split("T")[1]
        hour = int(time_part.split(":")[0])
        assert hour == 21
        assert "tiktok" in p["channels"]
        assert "youtube_shorts" in p["channels"]
        assert "instagram" in p["channels"]
