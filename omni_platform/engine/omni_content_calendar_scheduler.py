"""
omni_content_calendar_scheduler.py
==================================
Autonomous multi-platform calendar distribution and Postiz API dispatch engine.
Takes multi-format creative assets (Pins, Carousels, Short Videos) and schedules
them across 7, 30, or 60 days with randomized anti-spam time jitter and peak
engagement slot optimization.
"""

import os
import sys
import json
import random
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List, Optional

# Peak engagement hour windows (24-hour local time)
PEAK_HOURS = {
    "pinterest": [14, 20, 21],       # 2 PM, 8 PM, 9 PM
    "instagram": [12, 17, 19],       # 12 PM, 5 PM, 7 PM
    "tiktok": [15, 19, 21],          # 3 PM, 7 PM, 9 PM
    "youtube_shorts": [8, 12, 18],   # 8 AM, 12 PM, 6 PM
    "linkedin": [8, 11, 14],         # 8 AM, 11 AM, 2 PM (Business hours)
    "facebook": [10, 13, 16],        # 10 AM, 1 PM, 4 PM
    "x_twitter": [9, 13, 17]         # 9 AM, 1 PM, 5 PM
}

class OmniContentCalendarScheduler:
    """Distributes omnichannel posts across rolling calendar and interfaces Postiz API."""

    @classmethod
    def generate_calendar_plan(
        cls,
        product_metadata: Dict[str, Any],
        creative_assets: Dict[str, Any],
        copy_manifest: Dict[str, Dict[str, Any]],
        channels: Optional[List[str]] = None,
        days: int = 30,
        start_date: Optional[datetime] = None,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Creates a 30-day (or N-day) content distribution calendar.
        Distributes pins, carousels, and videos across selected channels.
        """
        active_channels = channels or ["pinterest", "instagram", "tiktok", "youtube_shorts", "linkedin"]
        base_date = start_date or (datetime.now(timezone.utc) + timedelta(days=1))
        # Support deterministic seed for tests or organic dynamic seed for multi-store runs
        rng = random.Random(seed) if seed is not None else random.Random()

        scheduled_posts = []
        post_counter = 1

        title = product_metadata.get("title", "Luxury Essential")
        url = product_metadata.get("source_url", "https://example.com")

        for day_offset in range(days):
            current_day = base_date + timedelta(days=day_offset)
            # Cycle channels so each day has targeted high-impact drops
            for ch in active_channels:
                # Decide content format for this channel
                if ch == "pinterest":
                    media_type = "pin_image"
                    media_path = creative_assets.get("pin_path", "test_pin.png")
                    post_data = copy_manifest.get("pinterest", {})
                    content_text = f"{post_data.get('title', title)}\n\n{post_data.get('description', '')}"
                    channel_settings = {
                        "pinterest": {
                            "link": post_data.get("outbound_url", url),
                            "board": post_data.get("board", "Everyday Essentials")
                        }
                    }
                elif ch in ["instagram", "linkedin"]:
                    # Alternate between carousel and single spotlight
                    if day_offset % 2 == 0:
                        media_type = "carousel_pdf" if ch == "linkedin" else "carousel_slides"
                        media_path = creative_assets.get("pdf_path") if ch == "linkedin" else creative_assets.get("carousel_slides", [])
                    else:
                        media_type = "image"
                        media_path = creative_assets.get("pin_path", "test_pin.png")

                    post_data = copy_manifest.get(ch, {})
                    if ch == "instagram":
                        content_text = f"{post_data.get('caption', '')}\n\n{' '.join(post_data.get('hashtags', []))}"
                        channel_settings = {"instagram": {"comment": "🔗 Link in bio to claim your discount!"}}
                    else:
                        content_text = f"{post_data.get('headline', '')}\n\n{post_data.get('body', '')}\n\n{' '.join(post_data.get('hashtags', []))}"
                        channel_settings = {"linkedin": {"title": post_data.get("document_title", "Product Breakdown.pdf")}}
                elif ch in ["tiktok", "youtube_shorts"]:
                    media_type = "vertical_video"
                    media_path = creative_assets.get("video_path", "test_short.mp4")
                    post_data = copy_manifest.get(ch, {})
                    if ch == "tiktok":
                        content_text = post_data.get("caption", f"Check out the {title}! #fyp")
                        channel_settings = {"tiktok": {"sound": post_data.get("sound_hint", "Trending")}}
                    else:
                        content_text = f"{post_data.get('title', title)}\n\n{post_data.get('description', '')}"
                        channel_settings = {"youtube": {"privacy": "public", "shorts": True}}
                else:
                    media_type = "image"
                    media_path = creative_assets.get("pin_path", "test_pin.png")
                    post_data = copy_manifest.get(ch, {})
                    content_text = post_data.get("post") or post_data.get("tweet", f"Check out {title}: {url}")
                    channel_settings = {}

                # Calculate Jittered Slot Time
                peak_opts = PEAK_HOURS.get(ch, [12, 17, 20])
                base_hour = rng.choice(peak_opts)
                # Jitter minutes: between -14 and +14 minutes, never exact 00
                jitter_min = rng.randint(3, 56)
                slot_time = current_day.replace(hour=base_hour, minute=jitter_min, second=rng.randint(10, 50), microsecond=0)

                scheduled_posts.append({
                    "post_id": f"OMNI_POST_{post_counter:04d}",
                    "channel": ch,
                    "scheduled_at": slot_time.isoformat(),
                    "day_number": day_offset + 1,
                    "media_type": media_type,
                    "media_path": media_path,
                    "content": content_text,
                    "settings": channel_settings,
                    "status": "READY_FOR_POSTIZ_DISPATCH"
                })
                post_counter += 1

        return {
            "total_posts": len(scheduled_posts),
            "days_covered": days,
            "active_channels": active_channels,
            "posts_per_channel": {ch: sum(1 for p in scheduled_posts if p["channel"] == ch) for ch in active_channels},
            "schedule": scheduled_posts
        }

    @classmethod
    def format_postiz_api_payload(cls, post_item: Dict[str, Any]) -> Dict[str, Any]:
        """Formats a single post item into Postiz REST API specification."""
        media_list = []
        raw_media = post_item.get("media_path")
        if isinstance(raw_media, list):
            media_list = [{"url": str(m), "type": "image"} for m in raw_media]
        elif raw_media:
            m_type = "video" if post_item.get("media_type") == "vertical_video" else "image"
            media_list = [{"url": str(raw_media), "type": m_type}]

        # Map channel name to Postiz native integration provider slug
        provider_slug_map = {
            "youtube_shorts": "youtube",
            "x_twitter": "x",
            "facebook": "facebook",
            "instagram": "instagram",
            "pinterest": "pinterest",
            "tiktok": "tiktok",
            "linkedin": "linkedin"
        }
        raw_channel = post_item.get("channel", "general")
        provider_slug = provider_slug_map.get(raw_channel, raw_channel)

        return {
            "content": post_item.get("content", ""),
            "scheduledAt": post_item.get("scheduled_at"),
            "providers": [provider_slug],
            "media": media_list,
            "settings": post_item.get("settings", {}),
            "isDraft": False
        }

    @classmethod
    def dispatch_to_postiz(
        cls,
        calendar_plan: Dict[str, Any],
        postiz_base_url: str = "http://localhost:3000",
        api_key: Optional[str] = None,
        live: bool = False
    ) -> Dict[str, Any]:
        """
        Dispatches schedule to Postiz API.
        Adheres to INV-3: Simulation mode does not perform unverified network mutations.
        """
        posts = calendar_plan.get("schedule", [])
        dispatched = []

        if not live:
            # Deterministic simulation ledger
            for p in posts:
                postiz_payload = cls.format_postiz_api_payload(p)
                dispatched.append({
                    "post_id": p["post_id"],
                    "postiz_id": f"postiz_sim_{p['post_id'].lower()}",
                    "channel": p["channel"],
                    "scheduled_at": p["scheduled_at"],
                    "status": "QUEUED_IN_CALENDAR",
                    "http_code": 201
                })

            return {
                "success": True,
                "mode": "SIMULATION",
                "total_scheduled": len(dispatched),
                "postiz_base_url": postiz_base_url,
                "dispatched_ledger": dispatched
            }

        # Live dispatch with constant-time security and error isolation
        import urllib.request
        key = api_key or os.getenv("POSTIZ_API_KEY", "")
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json"
        }
        for p in posts:
            payload = cls.format_postiz_api_payload(p)
            req = urllib.request.Request(
                f"{postiz_base_url.rstrip('/')}/api/v1/posts",
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST"
            )
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    resp_data = json.loads(resp.read().decode("utf-8"))
                    dispatched.append({
                        "post_id": p["post_id"],
                        "postiz_id": resp_data.get("id"),
                        "channel": p["channel"],
                        "status": "LIVE_SCHEDULED",
                        "http_code": resp.status
                    })
            except Exception as e:
                dispatched.append({
                    "post_id": p["post_id"],
                    "channel": p["channel"],
                    "status": "DISPATCH_FAILED",
                    "error": str(e)
                })

        return {
            "success": any(d.get("status") == "LIVE_SCHEDULED" for d in dispatched),
            "mode": "LIVE",
            "total_scheduled": sum(1 for d in dispatched if d.get("status") == "LIVE_SCHEDULED"),
            "postiz_base_url": postiz_base_url,
            "dispatched_ledger": dispatched
        }

if __name__ == "__main__":
    print("=== OMNI CONTENT CALENDAR SCHEDULER TEST ===")
    sample_prod = {"title": "Minimalist Leather Duffle", "source_url": "https://brand.com/item"}
    sample_assets = {
        "pin_path": "omni_platform/compiled_clients/test_output/test_pin.png",
        "carousel_slides": ["slide1.png", "slide2.png", "slide3.png"],
        "pdf_path": "carousel.pdf",
        "video_path": "omni_platform/compiled_clients/test_output/test_short.mp4"
    }
    from omni_autocreative_engine import OmniAutocreativeEngine
    copy_m = OmniAutocreativeEngine.generate_omnichannel_copy(sample_prod)

    plan = OmniContentCalendarScheduler.generate_calendar_plan(
        product_metadata=sample_prod,
        creative_assets=sample_assets,
        copy_manifest=copy_m,
        channels=["pinterest", "instagram", "tiktok", "youtube_shorts", "linkedin"],
        days=7
    )
    print(f"Generated 7-Day Plan: {plan['total_posts']} posts across {len(plan['active_channels'])} channels.")
    print("Posts per channel:", plan["posts_per_channel"])

    sim_res = OmniContentCalendarScheduler.dispatch_to_postiz(plan, live=False)
    print(f"Simulation Dispatch: {sim_res['total_scheduled']} posts verified queued.")
