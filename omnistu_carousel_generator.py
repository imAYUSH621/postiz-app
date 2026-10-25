"""
OmniStu Automated Carousel & Graphic Generator
===============================================
Zero-Cost Local Rendering Engine (Pillow / PIL)
Generates high-converting 1080x1350 (4:5) Instagram & LinkedIn multi-slide carousels
and interactive PDF carousels directly from product metadata and creator hooks.
"""

import os
import sys
import json
import argparse
from typing import List, Dict, Any
from PIL import Image, ImageDraw, ImageFont

# Canvas dimensions (Standard Instagram 4:5 Portrait / LinkedIn Document Carousel)
WIDTH = 1080
HEIGHT = 1350

# Modern Dark / High-Contrast Palette
PALETTES = {
    "dark_electric": {
        "bg": (15, 23, 42),          # Slate 900
        "card_bg": (30, 41, 59),     # Slate 800
        "card_border": (51, 65, 85), # Slate 700
        "accent": (56, 189, 248),    # Sky 400
        "accent_warm": (251, 146, 60), # Orange 400
        "text_primary": (248, 250, 252), # Slate 50
        "text_secondary": (148, 163, 184), # Slate 400
        "tag_bg": (14, 116, 144),    # Cyan 700
        "tag_text": (224, 242, 254), # Cyan 100
    },
    "midnight_amber": {
        "bg": (17, 24, 39),          # Gray 900
        "card_bg": (31, 41, 55),     # Gray 800
        "card_border": (75, 85, 99), # Gray 600
        "accent": (245, 158, 11),    # Amber 500
        "accent_warm": (239, 68, 68), # Red 500
        "text_primary": (255, 255, 255),
        "text_secondary": (156, 163, 175),
        "tag_bg": (180, 83, 9),
        "tag_text": (254, 243, 199),
    }
}

def get_font(size: int, bold: bool = False):
    font_names = [
        "arialbd.ttf" if bold else "arial.ttf",
        "seguiemb.ttf" if bold else "segoeui.ttf",
        "calibrib.ttf" if bold else "calibri.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except (IOError, OSError):
            continue
    return ImageFont.load_default()

def draw_header(draw: ImageDraw.Draw, palette: Dict[str, Any], brand_tag: str, current_slide: int, total_slides: int):
    # Brand Pill
    pill_text = f" OMNISTU | {brand_tag.upper()} "
    font_tag = get_font(24, bold=True)
    draw.rounded_rectangle([60, 60, 60 + 320, 110], radius=12, fill=palette["tag_bg"])
    draw.text((75, 72), pill_text, fill=palette["tag_text"], font=font_tag)

    # Slide Counter Pill
    counter_text = f"{current_slide}/{total_slides}"
    font_counter = get_font(22, bold=True)
    draw.rounded_rectangle([WIDTH - 150, 60, WIDTH - 60, 110], radius=12, fill=palette["card_bg"], outline=palette["card_border"], width=2)
    draw.text((WIDTH - 125, 74), counter_text, fill=palette["text_secondary"], font=font_counter)

def draw_footer(draw: ImageDraw.Draw, palette: Dict[str, Any], cta_hint: str):
    # Footer line
    draw.line([60, HEIGHT - 100, WIDTH - 60, HEIGHT - 100], fill=palette["card_border"], width=2)
    font_footer = get_font(22, bold=False)
    draw.text((60, HEIGHT - 75), "omnistu.com - The Autonomous Ecosystem", fill=palette["text_secondary"], font=font_footer)
    
    font_hint = get_font(22, bold=True)
    hint_text = cta_hint if cta_hint else "SWIPE >>"
    bbox = font_hint.getbbox(hint_text)
    hint_width = bbox[2] - bbox[0]
    draw.text((WIDTH - 60 - hint_width, HEIGHT - 75), hint_text, fill=palette["accent"], font=font_hint)

def wrap_text(text: str, font: ImageFont.ImageFont, max_width: int) -> List[str]:
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        current_line.append(word)
        test_str = " ".join(current_line)
        bbox = font.getbbox(test_str)
        if (bbox[2] - bbox[0]) > max_width:
            current_line.pop()
            lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def generate_cover_slide(palette: dict, data: dict, total_slides: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), color=palette["bg"])
    draw = ImageDraw.Draw(img)
    draw_header(draw, palette, data.get("category", "MARKETPLACE"), 1, total_slides)

    # Big Hook / Title
    title = data.get("title", "Revolutionizing Commerce & Services")
    font_title = get_font(68, bold=True)
    lines = wrap_text(title, font_title, WIDTH - 140)
    
    y = 260
    for line in lines:
        draw.text((70, y), line, fill=palette["text_primary"], font=font_title)
        y += 85

    # Accent Highlight Divider
    draw.rectangle([70, y + 20, 240, y + 28], fill=palette["accent"])
    y += 60

    # Subtitle / Pain Point
    subtitle = data.get("subtitle", "How OmniStu automates discovery, operations, and scale across channels.")
    font_sub = get_font(34, bold=False)
    sub_lines = wrap_text(subtitle, font_sub, WIDTH - 140)
    for line in sub_lines:
        draw.text((70, y), line, fill=palette["text_secondary"], font=font_sub)
        y += 48

    # Featured Badge / Stat Card
    stat_val = data.get("badge_stat", "10x Growth")
    stat_desc = data.get("badge_desc", "Automated distribution across 9 Instagram, LinkedIn & YT channels")
    
    card_top = HEIGHT - 380
    draw.rounded_rectangle([70, card_top, WIDTH - 70, card_top + 220], radius=20, fill=palette["card_bg"], outline=palette["accent"], width=2)
    
    font_stat = get_font(48, bold=True)
    draw.text((100, card_top + 35), stat_val, fill=palette["accent_warm"], font=font_stat)
    
    font_stat_desc = get_font(26, bold=False)
    desc_lines = wrap_text(stat_desc, font_stat_desc, WIDTH - 220)
    dy = card_top + 105
    for line in desc_lines:
        draw.text((100, dy), line, fill=palette["text_primary"], font=font_stat_desc)
        dy += 36

    draw_footer(draw, palette, "SWIPE TO REVEAL >>")
    return img

def generate_feature_slide(palette: dict, data: dict, slide_index: int, total_slides: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), color=palette["bg"])
    draw = ImageDraw.Draw(img)
    draw_header(draw, palette, data.get("category", "INSIGHT"), slide_index, total_slides)

    headline = data.get("headline", f"Step {slide_index - 1}: Strategic Advantage")
    font_head = get_font(52, bold=True)
    lines = wrap_text(headline, font_head, WIDTH - 140)
    y = 200
    for line in lines:
        draw.text((70, y), line, fill=palette["text_primary"], font=font_head)
        y += 68

    y += 30
    items = data.get("items", [])
    font_item_title = get_font(32, bold=True)
    font_item_body = get_font(26, bold=False)

    card_height = 200
    for idx, item in enumerate(items[:3]):
        top = y + (idx * (card_height + 25))
        # Card container
        draw.rounded_rectangle([70, top, WIDTH - 70, top + card_height], radius=16, fill=palette["card_bg"], outline=palette["card_border"], width=1)
        # Bullet number badge
        draw.rounded_rectangle([95, top + 30, 155, top + 90], radius=10, fill=palette["tag_bg"])
        draw.text((115, top + 42), f"0{idx+1}", fill=palette["accent"], font=get_font(26, bold=True))
        # Item Title
        item_title = item.get("title", "")
        draw.text((175, top + 32), item_title, fill=palette["text_primary"], font=font_item_title)
        # Item Body
        item_body = item.get("body", "")
        b_lines = wrap_text(item_body, font_item_body, WIDTH - 270)
        by = top + 80
        for bl in b_lines:
            draw.text((175, by), bl, fill=palette["text_secondary"], font=font_item_body)
            by += 34

    draw_footer(draw, palette, "NEXT >>" if slide_index < total_slides else "FINISH >>")
    return img

def generate_cta_slide(palette: dict, data: dict, total_slides: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), color=palette["bg"])
    draw = ImageDraw.Draw(img)
    draw_header(draw, palette, "TAKE ACTION", total_slides, total_slides)

    font_cta_title = get_font(60, bold=True)
    lines = wrap_text(data.get("cta_title", "Start Scaling With OmniStu Today"), font_cta_title, WIDTH - 140)
    y = 250
    for line in lines:
        draw.text((70, y), line, fill=palette["text_primary"], font=font_cta_title)
        y += 75

    y += 20
    font_cta_sub = get_font(30, bold=False)
    sub_lines = wrap_text(data.get("cta_subtitle", "Join thousands of sellers, creators, and service providers growing with 100% automated ecosystem distribution."), font_cta_sub, WIDTH - 140)
    for line in sub_lines:
        draw.text((70, y), line, fill=palette["text_secondary"], font=font_cta_sub)
        y += 44

    # Action Box
    y += 60
    draw.rounded_rectangle([70, y, WIDTH - 70, y + 260], radius=24, fill=palette["card_bg"], outline=palette["accent_warm"], width=3)
    
    font_url = get_font(42, bold=True)
    draw.text((120, y + 45), data.get("cta_url", "omnistu.com"), fill=palette["accent_warm"], font=font_url)
    
    font_steps = get_font(26, bold=False)
    steps = [
        "- Step 1: Claim your seller / provider workspace",
        "- Step 2: Auto-connect your content channels",
        "- Step 3: Let the autonomous engine publish & scale"
    ]
    sy = y + 115
    for step in steps:
        draw.text((120, sy), step, fill=palette["text_primary"], font=font_steps)
        sy += 38

    # Save & Share prompt
    font_save = get_font(26, bold=True)
    draw.text((70, HEIGHT - 220), "[SAVE] Save this post for your launch reference", fill=palette["accent"], font=font_save)
    draw.text((70, HEIGHT - 180), "[SHARE] Share with a founder or creator who needs this", fill=palette["text_secondary"], font=font_save)

    draw_footer(draw, palette, "FOLLOW @OMNISTU")
    return img

def render_carousel(payload: dict, output_dir: str) -> List[str]:
    os.makedirs(output_dir, exist_ok=True)
    palette = PALETTES.get(payload.get("theme", "dark_electric"), PALETTES["dark_electric"])
    
    slides_data = payload.get("slides", [])
    total_slides = len(slides_data) + 2  # Cover + features + CTA
    
    generated_files = []
    
    # 1. Cover Slide
    cover_img = generate_cover_slide(palette, payload.get("cover", {}), total_slides)
    cover_path = os.path.join(output_dir, "slide_01_cover.png")
    cover_img.save(cover_path, "PNG")
    generated_files.append(cover_path)
    
    # 2. Content Slides
    for idx, slide_content in enumerate(slides_data):
        slide_idx = idx + 2
        slide_img = generate_feature_slide(palette, slide_content, slide_idx, total_slides)
        slide_path = os.path.join(output_dir, f"slide_{slide_idx:02d}_content.png")
        slide_img.save(slide_path, "PNG")
        generated_files.append(slide_path)
        
    # 3. CTA Slide
    cta_img = generate_cta_slide(palette, payload.get("cta", {}), total_slides)
    cta_path = os.path.join(output_dir, f"slide_{total_slides:02d}_cta.png")
    cta_img.save(cta_path, "PNG")
    generated_files.append(cta_path)
    
    # Also assemble a PDF (LinkedIn Interactive Document Carousel)
    pdf_path = os.path.join(output_dir, "omnistu_carousel.pdf")
    pil_images = [Image.open(f).convert("RGB") for f in generated_files]
    if pil_images:
        pil_images[0].save(pdf_path, "PDF", resolution=100.0, save_all=True, append_images=pil_images[1:])
        generated_files.append(pdf_path)
        
    return generated_files

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OmniStu Automated Carousel Generator")
    parser.add_argument("--input", "-i", type=str, help="Path to input JSON payload", default=None)
    parser.add_argument("--output", "-o", type=str, help="Output directory", default="./generated_carousels")
    args = parser.parse_args()

    # Default demo sample if no input provided
    sample_payload = {
        "theme": "dark_electric",
        "cover": {
            "category": "ECOSYSTEM AUTOMATION",
            "title": "How to Automate 9 Instagram Accounts & LinkedIn With Zero Ad Spend",
            "subtitle": "The exact multi-channel distribution blueprint powering OmniStu.",
            "badge_stat": "9x REACH",
            "badge_desc": "Unified orchestration with self-hosted n8n + Postiz OSS."
        },
        "slides": [
            {
                "category": "THE BOTTLENECK",
                "headline": "Why Traditional Social Posting Fails",
                "items": [
                    {
                        "title": "Manual Reposting Burnout",
                        "body": "Copy-pasting the same video to 10 channels drains 4 hours every day."
                    },
                    {
                        "title": "Algorithm Spam Flags",
                        "body": "Publishing identical captions at the exact same minute triggers shadowbans."
                    },
                    {
                        "title": "Expensive Video API Traps",
                        "body": "Paid generative APIs cost $0.50-$2 per clip and drain startup cash reserves."
                    }
                ]
            },
            {
                "category": "THE ARCHITECTURE",
                "headline": "The 3-Pillar Autonomous Engine",
                "items": [
                    {
                        "title": "OmniStu Source of Truth",
                        "body": "One central catalog of verified products, founder clips, and case studies."
                    },
                    {
                        "title": "n8n Orchestration Core",
                        "body": "Intelligent triggers, AI caption tailoring, and jittered scheduling."
                    },
                    {
                        "title": "Postiz Publishing Gateway",
                        "body": "Self-hosted scheduler posting natively to all connected accounts."
                    }
                ]
            }
        ],
        "cta": {
            "cta_title": "Launch Your Autonomous Channel Fleet",
            "cta_subtitle": "Deploy this exact setup on your own server or join the OmniStu marketplace.",
            "cta_url": "auto.omnistu.com"
        }
    }

    payload = sample_payload
    if args.input and os.path.exists(args.input):
        with open(args.input, "r", encoding="utf-8") as f:
            payload = json.load(f)

    rendered = render_carousel(payload, args.output)
    print(json.dumps({"status": "success", "total_rendered": len(rendered), "files": rendered}, indent=2))
