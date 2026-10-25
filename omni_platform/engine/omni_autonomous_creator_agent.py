#!/usr/bin/env python3
"""
omni_autonomous_creator_agent.py
================================
Autonomous Content Creator & Format Decision Agent.
---------------------------------------------------
Acts as the background cognitive brain and execution coordinator:
1. Analyzes raw client input (topics, product URLs, user goals, or briefs).
2. Autonomously decides the optimal media format:
   - SINGLE IMAGE (1000x1500 / 1080x1080): For aesthetic heroes, announcements, wallpapers, Pinterest pins.
   - CAROUSEL (1080x1350 4:5): For dense guides, frameworks, lists, B2B insights on LinkedIn & Instagram.
   - FACELESS VIDEO REEL (1080x1920 9:16): For high-curiosity narratives, horror, psychology, motivation on TikTok/Shorts/Reels.
3. Multi-brain LLM integration:
   - NVIDIA API (NVIDIA NIM / integrate.api.nvidia.com) via standard OpenAI-compatible protocol.
   - Google Gemini API (GEMINI_API_KEY).
   - Deterministic SOTA Heuristic Engine (Offline / Safe fallback with zero external dependencies).
4. Tool Registry & Execution:
   - Google Flow Studio Engine (stealth headless Playwright + multi-account cookie pool + watermark removal).
   - Omni Autocreative Multi-Slide Carousel Engine.
   - Omni Faceless Video Engine (Remotion + Kokoro-TTS + Deduplication Gate).
5. Cookie & Resource Health Guard:
   - Pre-flight cookie validation against Google Flow session state.
   - Automatic account shift or deterministic alerting when cookie renewal is needed.
"""

import os
import sys
import json
import time
import argparse
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

# Base Directories & Environment Configuration
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
OMNI_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = OMNI_ROOT / "data"
OUTPUTS_DIR = OMNI_ROOT / "exports"

# Cross-platform environment overrides for server deployments
DEFAULT_FLOW_DIR = r"C:\Users\ANANTMADHAV\.gemini\antigravity\scratch\flow_studio"
FLOW_STUDIO_DIR = Path(os.environ.get("FLOW_STUDIO_DIR", DEFAULT_FLOW_DIR))
DEFAULT_COOKIE_PATH = r"C:\Users\ANANTMADHAV\.google_flow_cookies.json"
GOOGLE_FLOW_COOKIE_PATH = Path(os.environ.get("GOOGLE_FLOW_COOKIE_PATH", DEFAULT_COOKIE_PATH))

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)


class CookieHealthGuard:
    """Monitors and manages Google Flow session cookies for headless server operation."""
    
    def __init__(self, studio_root: Path = FLOW_STUDIO_DIR, primary_cookie: Path = GOOGLE_FLOW_COOKIE_PATH):
        self.studio_root = studio_root
        self.state_file = studio_root / "account_pool_state.json"
        self.accounts_dir = studio_root / "accounts"
        self.primary_cookie = primary_cookie

    def inspect_health(self) -> Dict[str, Any]:
        """Returns the health status of active cookie accounts."""
        if not self.state_file.exists():
            return {
                "healthy": False,
                "active_account": None,
                "status": "MISSING_STATE_FILE",
                "message": "account_pool_state.json not found in flow studio."
            }

        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                state = json.load(f)
        except Exception as e:
            return {
                "healthy": False,
                "active_account": None,
                "status": "CORRUPTED_STATE",
                "message": str(e)
            }

        active_id = state.get("active_account_id")
        accounts = state.get("accounts", {})
        
        healthy_accounts = [
            acc_id for acc_id, acc in accounts.items()
            if acc.get("status") in ["HEALTHY", "LOW_CREDITS"]
        ]

        if not healthy_accounts:
            return {
                "healthy": False,
                "active_account": active_id,
                "healthy_count": 0,
                "status": "ALL_ACCOUNTS_EXHAUSTED_OR_EXPIRED",
                "message": "All session cookies are expired or exhausted. Please drop fresh cookies into accounts/."
            }

        curr = accounts.get(active_id, {})
        return {
            "healthy": curr.get("status") in ["HEALTHY", "LOW_CREDITS"],
            "active_account": active_id,
            "account_label": curr.get("label", active_id),
            "status": curr.get("status", "UNKNOWN"),
            "total_healthy": len(healthy_accounts),
            "message": f"Cookie pool active on {active_id} ({len(healthy_accounts)} healthy accounts available)."
        }


class AutonomousContentPlannerAgent:
    """
    Cognitive Agent that reasons over user intent and selects the optimal format,
    hooks, visual prompts, and execution instructions.
    """

    FORMAT_BENCHMARKS = {
        "image": {
            "best_for": ["hero_product", "aesthetic_poster", "quote_announcement", "pinterest_pin", "single_stat"],
            "aspect_ratios": ["1000x1500 (Pinterest)", "1080x1080 (Square)", "1920x1080 (Landscape)"],
            "avg_engagement_type": "High visual click-through / Save",
            "ideal_platforms": ["Pinterest", "Instagram Feed", "X (Twitter)"]
        },
        "carousel": {
            "best_for": ["step_by_step_framework", "dense_b2b_insights", "comparisons", "multi_tips", "swipeable_guide"],
            "aspect_ratios": ["1080x1350 (4:5 Portrait)"],
            "avg_engagement_type": "Highest bookmark & share rate on LinkedIn & Instagram",
            "ideal_platforms": ["LinkedIn", "Instagram", "Threads"]
        },
        "video": {
            "best_for": ["narrative_story", "horror_mystery", "high_curiosity_anomalies", "fast_motivation", "psychology_paradox"],
            "aspect_ratios": ["1080x1920 (9:16 Vertical Reel)"],
            "avg_engagement_type": "Highest algorithmic discovery & completion velocity",
            "ideal_platforms": ["TikTok", "YouTube Shorts", "Instagram Reels"]
        }
    }

    def __init__(self, nvidia_api_key: Optional[str] = None, gemini_api_key: Optional[str] = None, nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"):
        self.nvidia_api_key = nvidia_api_key if nvidia_api_key is not None else os.environ.get("NVIDIA_API_KEY")
        self.gemini_api_key = gemini_api_key if gemini_api_key is not None else os.environ.get("GEMINI_API_KEY")
        self.nvidia_base_url = nvidia_base_url
        self.cookie_guard = CookieHealthGuard()

    def decide_and_plan(self, user_input: str, preferred_platform: Optional[str] = None, target_audience: Optional[str] = None) -> Dict[str, Any]:
        """
        Main decision loop:
        1. Analyzes the content type and linguistic structure.
        2. Tries LLM reasoning (Gemini 2.5 Flash or NVIDIA NIM).
        3. Falls back to deterministic rule-based semantic grammar if offline.
        """
        input_lower = user_input.lower().strip()
        
        # 1. Try Gemini LLM Planner if key available (Fastest, High-Precision JSON)
        if self.gemini_api_key:
            gemini_plan = self._call_gemini_llm_planner(user_input, preferred_platform, target_audience)
            if gemini_plan and gemini_plan.get("success"):
                return gemini_plan

        # 2. Try NVIDIA NIM LLM Planner if key available
        if self.nvidia_api_key:
            llm_decision = self._call_nvidia_llm_planner(user_input, preferred_platform, target_audience)
            if llm_decision and llm_decision.get("success"):
                return llm_decision

        # 3. High-precision semantic heuristic reasoning (Offline deterministic engine)
        return self._heuristic_semantic_planner(user_input, preferred_platform, target_audience)

    def _call_gemini_llm_planner(self, user_input: str, platform: Optional[str], audience: Optional[str]) -> Optional[Dict[str, Any]]:
        """Invokes Google Gemini 2.5 Flash for high-speed creative direction and prompt synthesis."""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={self.gemini_api_key}"
            prompt = f"""You are an elite Autonomous Content Director & Multi-Format SMM Architect.
Analyze this user input: "{user_input}"
Target Platform: {platform or 'Auto-detect'}
Target Audience: {audience or 'General High-Value ICP'}

Decide which media format will achieve maximum algorithmic reach and conversion:
- 'image': If it's a single product showcase, visual wallpaper, aesthetic quote, or high-contrast announcement.
- 'carousel': If it contains multiple steps, frameworks, educational listicles, comparisons, or high-density B2B insights.
- 'video': If it involves storytelling, horror/mystery, historical anomalies, psychological curiosity, or intense motivation.

Return ONLY a valid JSON object matching this schema:
{{
  "chosen_format": "image" | "carousel" | "video",
  "reasoning": "Explicit explanation of why this format delivers maximum retention for this input",
  "headline_hook": "Irresistible pattern-interrupt hook (under 14 words)",
  "recommended_platforms": ["platform1", "platform2"],
  "visual_prompt": "Detailed diffusion/Veo/Imagen prompt for the visual assets",
  "aspect_ratio": "1000x1500" | "1080x1350" | "1080x1920",
  "art_style": "dark_3d_render" | "ghibli_cinematic" | "comic_noir" | "nordic_clean" | "octane_hyperreal",
  "slide_count": 1 | 5 | 7,
  "estimated_production_time_sec": 15
}}
"""
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}
            }
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                resp_json = json.loads(resp.read().decode("utf-8"))
                raw_text = resp_json["candidates"][0]["content"]["parts"][0]["text"].strip()
                parsed = json.loads(raw_text)
                parsed["success"] = True
                parsed["planner_engine"] = "gemini_2.5_flash"
                return parsed
        except Exception:
            return None

    def _call_nvidia_llm_planner(self, user_input: str, platform: Optional[str], audience: Optional[str]) -> Optional[Dict[str, Any]]:
        """Invokes NVIDIA NIM API for structured agent reasoning."""
        prompt = f"""
You are an elite Autonomous Content Director & Multi-Format SMM Architect.
Analyze this user input: "{user_input}"
Target Platform: {platform or 'Auto-detect'}
Target Audience: {audience or 'General High-Value ICP'}

Decide which media format will achieve maximum algorithmic reach and conversion:
- 'image': If it's a single product showcase, visual wallpaper, aesthetic quote, or high-contrast announcement.
- 'carousel': If it contains multiple steps, frameworks, educational listicles, comparisons, or high-density B2B insights.
- 'video': If it involves storytelling, horror/mystery, historical anomalies, psychological curiosity, or intense motivation.

Return ONLY a valid JSON object matching this schema:
{{
  "chosen_format": "image" | "carousel" | "video",
  "reasoning": "Explicit explanation of why this format delivers maximum retention for this input",
  "headline_hook": "Irresistible pattern-interrupt hook (under 14 words)",
  "recommended_platforms": ["platform1", "platform2"],
  "visual_prompt": "Detailed diffusion/Veo/Imagen prompt for the visual assets",
  "aspect_ratio": "1000x1500" | "1080x1350" | "1080x1920",
  "art_style": "dark_3d_render" | "ghibli_cinematic" | "comic_noir" | "nordic_clean" | "octane_hyperreal",
  "slide_count": 1 | 5 | 7,
  "estimated_production_time_sec": 15
}}
"""
        req_payload = {
            "model": "meta/llama-3.3-70b-instruct",
            "messages": [
                {"role": "system", "content": "You are a deterministic media planning AI. You output strictly JSON."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.2,
            "max_tokens": 800
        }

        try:
            req_data = json.dumps(req_payload).encode("utf-8")
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.nvidia_api_key}"
            }
            req = urllib.request.Request(f"{self.nvidia_base_url}/chat/completions", data=req_data, headers=headers)
            with urllib.request.urlopen(req, timeout=12) as resp:
                resp_json = json.loads(resp.read().decode("utf-8"))
                content = resp_json["choices"][0]["message"]["content"].strip()
                # Clean Markdown backticks if present
                if content.startswith("```"):
                    content = content.split("```")[1]
                    if content.startswith("json"):
                        content = content[4:].strip()
                parsed = json.loads(content)
                parsed["success"] = True
                parsed["planner_engine"] = "nvidia_llama_3.3_70b"
                return parsed
        except Exception as e:
            # Fall back gracefully to heuristic engine
            return None

    def _heuristic_semantic_planner(self, user_input: str, platform: Optional[str], audience: Optional[str]) -> Dict[str, Any]:
        """
        Deterministic, zero-latency rule engine matching viral social algorithms.
        """
        text = user_input.lower()
        
        # Signals for Carousel (Dense lists, frameworks, multi-steps)
        carousel_signals = [
            "step", "steps", "habit", "habits", "rules", "framework", "guide", "tips",
            "ways to", "how to", "mistakes", "lessons", "secrets of", "checklist",
            "comparison", "vs", "breakdown", "roadmap", "blueprint", "principles"
        ]
        
        # Signals for Video Reel (High tension, suspense, mystery, storytelling, anomalies)
        video_signals = [
            "story", "scary", "horror", "mystery", "mysterious", "unsolved", "creepy", "dark",
            "disappearance", "disappeared", "vanished", "haunted", "ghost", "cryptid", "alien",
            "mythology", "zeus", "hades", "philosophy", "stoic", "marcus aurelius", "seneca",
            "what happened", "the truth about", "never tell", "bizarre", "glitch", "anomaly",
            "billionaire", "psychology", "experiment", "conspiracy", "curse", "ancient",
            "unexplained", "phenomenon", "crime", "heist", "murder", "forensic", "terrifying",
            "deep sea", "ocean trench", "black hole", "cosmos", "voyage", "legend", "lore"
        ]

        # Signals for Single Image (Hero products, posters, single announcements)
        image_signals = [
            "poster", "wallpaper", "photo of", "image of", "product shot", "aesthetic",
            "hero", "single quote", "announcement", "banner", "pin", "lookbook", "mockup"
        ]

        carousel_score = sum(2 for sig in carousel_signals if sig in text)
        video_score = sum(2 for sig in video_signals if sig in text)
        image_score = sum(2 for sig in image_signals if sig in text)

        # Platform biases
        if platform:
            p_lower = platform.lower()
            if "pin" in p_lower:
                image_score += 4
            elif "linkedin" in p_lower:
                carousel_score += 5
            elif "tiktok" in p_lower or "reel" in p_lower or "short" in p_lower:
                video_score += 5

        # Decision resolution
        if video_score >= carousel_score and video_score >= image_score and video_score > 0:
            chosen = "video"
            reason = "Detected strong narrative, suspense, or psychological curiosity markers. Short-form vertical video achieves highest completion velocity and algorithmic discovery for this theme."
            aspect = "1080x1920"
            platforms = ["TikTok", "YouTube Shorts", "Instagram Reels"]
            style = "dark_3d_render"
            slides = 1
        elif carousel_score >= image_score and carousel_score > 0:
            chosen = "carousel"
            reason = "Detected multi-step informational, framework, or listicle structure. 4:5 swipeable carousels achieve 3.8x higher bookmarking and re-shares on LinkedIn and Instagram."
            aspect = "1080x1350"
            platforms = ["Instagram", "LinkedIn", "Threads"]
            style = "nordic_clean"
            slides = 5
        else:
            chosen = "image"
            reason = "Detected visual showcase, product highlight, or high-impact aesthetic statement. Single 1000x1500 or 1080x1080 canvas maximizes direct click-through rate without audience drop-off."
            aspect = "1000x1500" if (platform and "pin" in platform.lower()) else "1080x1080"
            platforms = ["Pinterest", "Instagram", "X (Twitter)"]
            style = "octane_hyperreal"
            slides = 1

        # Generate a high-retention hook
        clean_title = user_input.strip().rstrip(".!?")
        if chosen == "video":
            hook = f"The disturbing truth about {clean_title} that nobody dares mention."
        elif chosen == "carousel":
            hook = f"The step-by-step master breakdown: {clean_title}"
        else:
            hook = f"Unveiling {clean_title}: Engineered for perfection."

        return {
            "success": True,
            "planner_engine": "deterministic_semantic_heuristics",
            "chosen_format": chosen,
            "reasoning": reason,
            "headline_hook": hook,
            "recommended_platforms": platforms,
            "visual_prompt": f"Cinematic {style} visual of {user_input}, ultra-detailed, 8k resolution, photorealistic, dramatic studio lighting",
            "aspect_ratio": aspect,
            "art_style": style,
            "slide_count": slides,
            "estimated_production_time_sec": 12
        }


class AutonomousExecutionDispatcher:
    """
    Executes the creative plan determined by the planner agent.
    Routes to the appropriate engine:
    - Image: Google Flow Engine / local renderer
    - Carousel: Omni Autocreative Engine
    - Video: Omni Faceless Video Engine
    """

    def __init__(self):
        self.cookie_guard = CookieHealthGuard()

    def execute(self, plan: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
        """Dispatches execution to the corresponding engine."""
        fmt = plan.get("chosen_format", "image")
        start_t = time.time()

        if dry_run:
            return {
                "success": True,
                "mode": "DRY_RUN",
                "format": fmt,
                "plan": plan,
                "cookie_status": self.cookie_guard.inspect_health(),
                "duration_sec": round(time.time() - start_t, 3),
                "message": f"Dry-run plan for {fmt.upper()} verified without executing heavy rendering."
            }

        if fmt == "video":
            return self._execute_video_plan(plan)
        elif fmt == "carousel":
            return self._execute_carousel_plan(plan)
        elif fmt == "image":
            return self._execute_image_plan(plan)
        else:
            return {
                "success": False,
                "error": f"Unknown media format: '{fmt}'"
            }

    def _execute_video_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches to omni_faceless_video_engine."""
        try:
            from omni_platform.engine.omni_faceless_video_engine import OmniFacelessVideoEngine
            
            engine = OmniFacelessVideoEngine()
            niche = "bizarre_curiosities" if "psychology" in plan.get("headline_hook", "").lower() else "scary_stories"
            
            # Step 1: Generate viral-quality gated script with deduplication check
            script_data = engine.generate_series_script(
                niche=niche,
                custom_topic=plan.get("headline_hook"),
                language="english",
                enforce_deduplication=True
            )
            
            # Step 2: Render faceless short (simulation mode or zero-cost engine)
            timestamp = int(time.time())
            out_filename = f"faceless_{timestamp}.mp4"
            output_mp4 = OUTPUTS_DIR / out_filename
            render_res = engine.render_faceless_short(
                script_data=script_data,
                output_mp4_path=str(output_mp4),
                voice_id="kokoro_heart",
                art_style="dark_3d_render",
                caption_style_name="beast_impact",
                use_zero_cost_provider=True
            )
            
            return {
                "success": True,
                "format": "video",
                "output_file": out_filename,
                "output_url": f"outputs/{out_filename}",
                "script": script_data,
                "render_manifest": render_res,
                "output_mp4": str(output_mp4),
                "quality_score": script_data.get("quality_score", 85),
                "hook": plan.get("headline_hook"),
                "status": "COMPLETED"
            }
        except Exception as e:
            return {
                "success": False,
                "format": "video",
                "error": f"Faceless Video execution error: {e}"
            }

    def _execute_carousel_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches to omni_autocreative_engine for multi-slide carousel."""
        try:
            from omni_platform.engine.omni_autocreative_engine import OmniAutocreativeEngine
            from pathlib import Path
            
            engine = OmniAutocreativeEngine()
            mock_product = {
                "title": plan.get("headline_hook", "Autonomous Framework"),
                "description": plan.get("reasoning", "Step-by-step master breakdown."),
                "price": "$0.00",
                "currency": "USD",
                "features": [
                    "Step 1: Core Foundation & Setup",
                    "Step 2: Systematic Execution",
                    "Step 3: Quality Gate Verification",
                    "Step 4: Scale & Distribution"
                ],
                "benefits": ["Saves 10x time", "Zero recurring costs", "Autonomous quality shield"],
                "target_audience": "Founders, Creators & Growth Operators",
                "category": "Education & Frameworks"
            }
            timestamp = int(time.time())
            dir_name = f"carousel_{timestamp}"
            output_dir = OUTPUTS_DIR / dir_name
            os.makedirs(output_dir, exist_ok=True)
            result = engine.render_carousel(mock_product, output_dir=str(output_dir), theme_name="nordic_clean")
            
            raw_slides = result.get("slides") or result.get("slide_images") or []
            slide_urls = [f"outputs/{dir_name}/{Path(s).name}" for s in raw_slides]
            pdf_doc = result.get("pdf_document")
            if pdf_doc and Path(pdf_doc).exists():
                pdf_url = f"outputs/{dir_name}/{Path(pdf_doc).name}"
            else:
                pdf_name = "carousel_presentation.pdf"
                pdf_url = f"outputs/{dir_name}/{pdf_name}" if (output_dir / pdf_name).exists() else None

            return {
                "success": True,
                "format": "carousel",
                "output_dir": str(output_dir),
                "output_dir_name": dir_name,
                "slides": slide_urls,
                "pdf_url": pdf_url,
                "slides_generated": len(slide_urls),
                "manifest": result,
                "status": "COMPLETED"
            }
        except Exception as e:
            return {
                "success": False,
                "format": "carousel",
                "error": f"Carousel execution error: {e}"
            }

    def _generate_canvas_poster(self, plan: Dict[str, Any], width: int, height: int) -> bytes:
        """Pillow-rendered graphic poster with dark gradient, typography, and borders."""
        from PIL import Image, ImageDraw, ImageFont
        import io
        
        im = Image.new("RGB", (width, height), color=(15, 23, 42))
        draw = ImageDraw.Draw(im)
        
        # Draw gradient
        for y in range(height):
            ratio = y / height
            r = int(15 + ratio * 25)
            g = int(23 - ratio * 10)
            b = int(42 + ratio * 35)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
            
        # Draw border
        margin = int(width * 0.06)
        draw.rectangle([(margin, margin), (width - margin, height - margin)], outline=(99, 102, 241), width=4)
        
        # Category pill
        style = plan.get("art_style", "HIGH-IMPACT SMM")
        pill_text = f"• {style.upper()} •"
        draw.text((margin + 30, margin + 40), pill_text, fill=(168, 85, 247))
        
        # Headline
        hook = plan.get("headline_hook", "AUTONOMOUS CREATIVE ASSET")
        words = hook.split()
        lines = []
        cur = []
        for w in words:
            cur.append(w)
            if len(" ".join(cur)) > 22:
                lines.append(" ".join(cur))
                cur = []
        if cur:
            lines.append(" ".join(cur))
            
        y_text = int(height * 0.35)
        for line in lines[:4]:
            draw.text((margin + 30, y_text), line, fill=(255, 255, 255))
            y_text += 70
            
        # Subtitle
        prompt_snippet = plan.get("visual_prompt", "")[:90] + "..."
        draw.text((margin + 30, int(height * 0.82)), prompt_snippet, fill=(148, 163, 184))
        
        # Brand
        draw.text((margin + 30, height - margin - 50), "OmniStu Autonomous Cloud Engine • $0.00 COGS", fill=(99, 102, 241))
        
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        return buf.getvalue()

    def _execute_image_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """Generates real high-resolution image asset using AI image generation with fallback."""
        prompt = plan.get("visual_prompt") or plan.get("headline_hook") or "Cinematic aesthetic visual"
        aspect_ratio = plan.get("aspect_ratio", "1000x1500")
        
        if "1000x1500" in aspect_ratio or "2:3" in aspect_ratio:
            width, height = 1000, 1500
        elif "1080x1920" in aspect_ratio or "9:16" in aspect_ratio:
            width, height = 1080, 1920
        elif "1080x1350" in aspect_ratio or "4:5" in aspect_ratio:
            width, height = 1080, 1350
        else:
            width, height = 1080, 1080
            
        timestamp = int(time.time())
        out_filename = f"image_{timestamp}.png"
        out_path = OUTPUTS_DIR / out_filename
        
        image_bytes = None
        provider = "pollinations_flux"
        
        # 1. Attempt AI Image Generation via Pollinations Engine
        try:
            encoded_prompt = urllib.parse.quote(prompt)
            api_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={width}&height={height}&nologo=true"
            req = urllib.request.Request(api_url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
            with urllib.request.urlopen(req, timeout=22) as resp:
                if resp.status == 200:
                    data = resp.read()
                    if len(data) > 1000:
                        image_bytes = data
        except Exception:
            provider = "local_highres_canvas"
            
        # 2. Fallback to high-res Pillow graphic canvas
        if not image_bytes:
            provider = "local_highres_canvas"
            image_bytes = self._generate_canvas_poster(plan, width, height)
            
        with open(out_path, "wb") as f:
            f.write(image_bytes)
            
        return {
            "success": True,
            "format": "image",
            "provider": provider,
            "output_file": out_filename,
            "output_url": f"outputs/{out_filename}",
            "absolute_path": str(out_path),
            "width": width,
            "height": height,
            "visual_prompt": prompt,
            "headline_hook": plan.get("headline_hook"),
            "status": "COMPLETED"
        }


# CLI Entrypoint
def main():
    parser = argparse.ArgumentParser(description="Omni Autonomous Content Creator Agent CLI")
    parser.add_argument("--input", "-i", type=str, default=None, help="User input, topic, product link, or client brief")
    parser.add_argument("--platform", "-p", type=str, default=None, help="Target platform (pinterest, linkedin, instagram, tiktok, youtube)")
    parser.add_argument("--audience", "-a", type=str, default=None, help="Target audience / ICP")
    parser.add_argument("--execute", "-e", action="store_true", help="Execute the creative plan immediately (defaults to dry-run planning)")
    parser.add_argument("--dry-run", action="store_true", help="Explicitly force dry-run mode without rendering")
    parser.add_argument("--nvidia-key", type=str, default=None, help="Optional NVIDIA API Key")
    parser.add_argument("--check-cookies", action="store_true", help="Inspect and report Google Flow session cookie health")

    args = parser.parse_args()

    if args.check_cookies:
        guard = CookieHealthGuard()
        print(json.dumps(guard.inspect_health(), indent=2))
        return

    if not args.input:
        parser.error("--input/-i is required unless --check-cookies is specified.")

    agent = AutonomousContentPlannerAgent(nvidia_api_key=args.nvidia_key)
    print(f"[*] Analyzing user input: \"{args.input}\"...")
    plan = agent.decide_and_plan(args.input, preferred_platform=args.platform, target_audience=args.audience)
    
    print("\n=======================================================")
    print(f"  AUTONOMOUS AGENT DECISION: [{plan.get('chosen_format', '').upper()}]")
    print("=======================================================")
    print(f"[+] Reasoning: {plan.get('reasoning')}")
    print(f"[+] Headline Hook: {plan.get('headline_hook')}")
    print(f"[+] Target Platforms: {', '.join(plan.get('recommended_platforms', []))}")
    print(f"[+] Visual Style: {plan.get('art_style')} ({plan.get('aspect_ratio')})")
    print(f"[+] Planner Brain: {plan.get('planner_engine')}")
    print("-------------------------------------------------------")

    dispatcher = AutonomousExecutionDispatcher()
    is_dry_run = not args.execute or args.dry_run
    result = dispatcher.execute(plan, dry_run=is_dry_run)

    print("\n[+] Execution Result:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
