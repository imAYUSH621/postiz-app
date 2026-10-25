"""
test_autonomous_creator_agent.py
================================
Unit tests for the Autonomous Content Creator Agent, Format Decision Engine,
Cookie Health Guard, and Execution Dispatcher.
"""

import os
import sys
import json
import pytest
from pathlib import Path

# Add project root to path
OMNI_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(OMNI_ROOT.parent))

from omni_platform.engine.omni_autonomous_creator_agent import (
    CookieHealthGuard,
    AutonomousContentPlannerAgent,
    AutonomousExecutionDispatcher
)


def test_cookie_health_guard_inspect():
    guard = CookieHealthGuard()
    health = guard.inspect_health()
    assert isinstance(health, dict)
    assert "healthy" in health
    assert "status" in health
    assert "active_account" in health
    # In our verified environment, account_1 should be healthy or recognized
    assert health["status"] in ["HEALTHY", "LOW_CREDITS", "MISSING_STATE_FILE", "ALL_ACCOUNTS_EXHAUSTED_OR_EXPIRED"]


def test_format_decision_carousel_listicle():
    agent = AutonomousContentPlannerAgent()
    plan = agent.decide_and_plan("7 brutal lessons from scaling a SaaS from 0 to 1M ARR")
    assert plan["success"] is True
    assert plan["chosen_format"] == "carousel"
    assert plan["aspect_ratio"] == "1080x1350"
    assert "LinkedIn" in plan["recommended_platforms"]
    assert plan["slide_count"] >= 4
    assert len(plan["headline_hook"]) > 0


def test_format_decision_video_suspense_narrative():
    agent = AutonomousContentPlannerAgent()
    plan = agent.decide_and_plan("The dark psychology behind billionaire negotiations and manipulation")
    assert plan["success"] is True
    assert plan["chosen_format"] == "video"
    assert plan["aspect_ratio"] == "1080x1920"
    assert "TikTok" in plan["recommended_platforms"]
    assert plan["art_style"] in ["dark_3d_render", "comic_noir", "ghibli_cinematic", "octane_hyperreal"]
    assert len(plan["headline_hook"]) > 0


def test_format_decision_image_hero_mockup():
    agent = AutonomousContentPlannerAgent()
    plan = agent.decide_and_plan("Minimalist ergonomic mechanical keyboard walnut wood desk aesthetic mockup")
    assert plan["success"] is True
    assert plan["chosen_format"] == "image"
    assert "Pinterest" in plan["recommended_platforms"] or "Instagram" in plan["recommended_platforms"]
    assert plan["slide_count"] == 1


def test_platform_bias_pinterest():
    agent = AutonomousContentPlannerAgent()
    plan = agent.decide_and_plan("Aesthetic matcha latte recipe card", preferred_platform="pinterest")
    assert plan["success"] is True
    assert plan["chosen_format"] == "image"
    assert plan["aspect_ratio"] == "1000x1500"


def test_dispatcher_dry_run_all_formats():
    dispatcher = AutonomousExecutionDispatcher()
    for fmt in ["image", "carousel", "video"]:
        mock_plan = {
            "chosen_format": fmt,
            "headline_hook": f"Testing {fmt} format",
            "reasoning": "Verification testing",
            "aspect_ratio": "1080x1920" if fmt == "video" else "1080x1350",
            "art_style": "dark_3d_render"
        }
        res = dispatcher.execute(mock_plan, dry_run=True)
        assert res["success"] is True
        assert res["mode"] == "DRY_RUN"
        assert res["format"] == fmt


def test_dispatcher_execution_carousel():
    dispatcher = AutonomousExecutionDispatcher()
    plan = {
        "chosen_format": "carousel",
        "headline_hook": "4 Rules of High-Output Founders",
        "reasoning": "High-density actionable framework.",
        "slide_count": 4,
        "art_style": "nordic_clean",
        "aspect_ratio": "1080x1350"
    }
    result = dispatcher.execute(plan, dry_run=False)
    assert result["success"] is True
    assert result["format"] == "carousel"
    assert "output_dir" in result
    assert result["status"] == "COMPLETED"


def test_dispatcher_execution_video_pipeline():
    dispatcher = AutonomousExecutionDispatcher()
    plan = {
        "chosen_format": "video",
        "headline_hook": "The forgotten ancient Roman curse tablet discovered underground",
        "reasoning": "Historical dark curiosity.",
        "slide_count": 1,
        "art_style": "dark_3d_render",
        "aspect_ratio": "1080x1920"
    }
    result = dispatcher.execute(plan, dry_run=False)
    assert result["success"] is True
    assert result["format"] == "video"
    assert result["quality_score"] >= 80
    assert result["status"] == "COMPLETED"


def test_nvidia_llm_planner_fallback_graceful():
    # Test with dummy key to verify graceful fallback to deterministic heuristics
    agent = AutonomousContentPlannerAgent(nvidia_api_key="invalid_dummy_key_for_test")
    plan = agent.decide_and_plan("3 step framework to master public speaking")
    assert plan["success"] is True
    assert plan["chosen_format"] == "carousel"
    assert plan["planner_engine"] == "deterministic_semantic_heuristics"
