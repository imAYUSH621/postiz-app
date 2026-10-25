#!/usr/bin/env python3
"""
omni_cloud_server.py
====================
Cloud HTTP Microservice & Interactive Studio Dashboard.
Runs on port 7860 on the cloud server behind Nginx.
Endpoints:
- GET  /health            : Health check & memory footprint
- GET  /                  : Interactive Web Studio UI
- POST /api/v1/decide     : Autonomous format decision engine (Image vs Carousel vs Video)
- POST /api/v1/generate   : Full autonomous creative generation & rendering
- GET  /outputs/{filename}: Static asset server for generated MP4s, PNGs, and PDFs
"""

import os
import sys
import json
import time
import psutil
from pathlib import Path
from typing import Dict, Any, Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add project root to path
OMNI_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = OMNI_ROOT.parent
sys.path.insert(0, str(WORKSPACE_ROOT))

# AI credentials loaded strictly from environment / .env (Rule 6 compliant)
# Set GEMINI_API_KEY and NVIDIA_API_KEY in your local .env or system environment

from omni_platform.engine.omni_autonomous_creator_agent import (
    AutonomousContentPlannerAgent,
    AutonomousExecutionDispatcher,
    CookieHealthGuard
)

OUTPUTS_DIR = OMNI_ROOT / "exports"
os.makedirs(OUTPUTS_DIR, exist_ok=True)

app = FastAPI(
    title="Omni Autonomous Content Creator Cloud Service",
    description="Autonomous Media Format Decision & Multi-Format SMM Generation Engine",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

planner_agent = AutonomousContentPlannerAgent()
dispatcher = AutonomousExecutionDispatcher()
cookie_guard = CookieHealthGuard()


class ContentRequest(BaseModel):
    input: str
    platform: Optional[str] = None
    audience: Optional[str] = None
    execute: bool = True
    dry_run: bool = False
    nvidia_key: Optional[str] = None
    gemini_key: Optional[str] = None


@app.get("/health")
def health():
    mem = psutil.virtual_memory()
    cookies = cookie_guard.inspect_health()
    return {
        "status": "HEALTHY",
        "service": "omni_autonomous_creator_cloud_agent",
        "system": {
            "total_ram_mb": round(mem.total / (1024 * 1024), 1),
            "available_ram_mb": round(mem.available / (1024 * 1024), 1),
            "ram_used_pct": mem.percent
        },
        "cookies": cookies,
        "capabilities": [
            "image_1000x1500_pinterest",
            "carousel_1080x1350_linkedin_instagram",
            "faceless_video_1080x1920_tiktok_shorts_reels",
            "dual_brain_nvidia_nim_plus_deterministic_heuristics",
            "gemini_2.5_flash_creative_director",
            "pollinations_flux_highres_image_renderer"
        ],
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
    }


@app.post("/api/v1/decide")
def decide_format(req: ContentRequest):
    if not req.input.strip():
        raise HTTPException(status_code=400, detail="Input prompt or topic is required.")
    
    agent = AutonomousContentPlannerAgent(nvidia_api_key=req.nvidia_key, gemini_api_key=req.gemini_key)
    plan = agent.decide_and_plan(req.input, preferred_platform=req.platform, target_audience=req.audience)
    return {
        "success": True,
        "plan": plan
    }


@app.post("/api/v1/generate")
def generate_content(req: ContentRequest):
    if not req.input.strip():
        raise HTTPException(status_code=400, detail="Input prompt or topic is required.")
    
    agent = AutonomousContentPlannerAgent(nvidia_api_key=req.nvidia_key, gemini_api_key=req.gemini_key)
    plan = agent.decide_and_plan(req.input, preferred_platform=req.platform, target_audience=req.audience)
    
    # Execute plan
    is_dry_run = req.dry_run or not req.execute
    result = dispatcher.execute(plan, dry_run=is_dry_run)
    
    return {
        "success": result.get("success", False),
        "plan": plan,
        "execution": result
    }


@app.get("/outputs/{filepath:path}")
def serve_output(filepath: str):
    file_path = OUTPUTS_DIR / filepath
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    media_type = "image/png"
    if filepath.endswith(".mp4"):
        media_type = "video/mp4"
    elif filepath.endswith(".pdf"):
        media_type = "application/pdf"
    elif filepath.endswith(".json"):
        media_type = "application/json"
    elif filepath.endswith(".jpg") or filepath.endswith(".jpeg"):
        media_type = "image/jpeg"
        
    return FileResponse(file_path, media_type=media_type)


@app.get("/", response_class=HTMLResponse)
@app.get("/studio", response_class=HTMLResponse)
def serve_studio_ui():
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Omni Creator Agent — Autonomous Cloud Studio</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <style>
    body { background-color: #0B0F19; color: #E2E8F0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    .glass-card { background: rgba(17, 24, 39, 0.75); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.08); }
    .gradient-btn { background: linear-gradient(135deg, #6366F1 0%, #A855F7 100%); }
    .badge-fmt { padding: 4px 10px; border-radius: 9999px; font-weight: 700; font-size: 0.75rem; text-transform: uppercase; }
  </style>
</head>
<body class="min-h-screen flex flex-col justify-between">
  <!-- Top Bar -->
  <header class="border-b border-gray-800 bg-gray-900/50 backdrop-blur px-6 py-4 flex items-center justify-between">
    <div class="flex items-center space-x-3">
      <div class="w-10 h-10 rounded-xl bg-indigo-600 flex items-center justify-center text-white font-bold text-xl shadow-lg shadow-indigo-500/30">
        <i class="fa-solid fa-wand-magic-sparkles"></i>
      </div>
      <div>
        <h1 class="font-bold text-lg text-white">Omni Creator Cloud Agent</h1>
        <p class="text-xs text-gray-400">Autonomous Content & Format Decision Engine • $0.00 COGS</p>
      </div>
    </div>
    <div class="flex items-center space-x-4">
      <span id="health-badge" class="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 flex items-center gap-2">
        <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> Cloud Online (Port 7860)
      </span>
      <a href="/health" target="_blank" class="text-xs text-indigo-400 hover:text-indigo-300 transition">/health JSON</a>
    </div>
  </header>

  <!-- Main Container -->
  <main class="max-w-6xl mx-auto px-4 py-8 flex-1 w-full grid grid-cols-1 lg:grid-cols-12 gap-8">
    <!-- Left Input Panel -->
    <div class="lg:col-span-5 flex flex-col space-y-6">
      <div class="glass-card rounded-2xl p-6 shadow-xl space-y-5">
        <h2 class="text-lg font-bold text-white flex items-center gap-2">
          <i class="fa-solid fa-bolt text-indigo-400"></i> Client Request Intake
        </h2>
        
        <div>
          <label class="block text-xs font-semibold text-gray-400 mb-2 uppercase tracking-wider">Topic, Link or Brief</label>
          <textarea id="input-text" rows="4" class="w-full bg-gray-900/80 border border-gray-700 rounded-xl p-3 text-sm text-white focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition" placeholder="e.g. 5 brutal habits that destroy your focus and dopamine..."></textarea>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-xs font-semibold text-gray-400 mb-2 uppercase tracking-wider">Target Channel</label>
            <select id="platform-select" class="w-full bg-gray-900/80 border border-gray-700 rounded-xl p-2.5 text-sm text-white focus:outline-none focus:border-indigo-500">
              <option value="">Auto-Detect (Agent Decides)</option>
              <option value="tiktok_reels">TikTok / IG Reels / Shorts</option>
              <option value="linkedin">LinkedIn</option>
              <option value="instagram">Instagram</option>
              <option value="pinterest">Pinterest (2:3)</option>
              <option value="x_twitter">X / Twitter</option>
            </select>
          </div>
          <div>
            <label class="block text-xs font-semibold text-gray-400 mb-2 uppercase tracking-wider">Target Audience</label>
            <input id="audience-text" type="text" class="w-full bg-gray-900/80 border border-gray-700 rounded-xl p-2.5 text-sm text-white focus:outline-none focus:border-indigo-500" placeholder="e.g. Founders, B2B Operators">
          </div>
        </div>

        <div class="flex items-center space-x-3 pt-2">
          <input type="checkbox" id="exec-checkbox" checked class="w-4 h-4 text-indigo-600 rounded bg-gray-900 border-gray-700 focus:ring-indigo-500">
          <label for="exec-checkbox" class="text-xs text-gray-300">Execute full rendering (Uncheck for instant decision plan only)</label>
        </div>

        <button id="btn-generate" onclick="runGeneration()" class="w-full gradient-btn text-white font-bold py-3.5 rounded-xl shadow-lg shadow-indigo-500/25 hover:opacity-95 transition flex items-center justify-center space-x-2">
          <i class="fa-solid fa-play"></i>
          <span>Run Autonomous Engine</span>
        </button>
      </div>

      <!-- Quick Examples -->
      <div class="glass-card rounded-2xl p-4">
        <p class="text-xs font-semibold text-gray-400 mb-2 uppercase">Quick Test Prompts:</p>
        <div class="flex flex-wrap gap-2">
          <button onclick="setPrompt('5 habits that destroy your focus and dopamine', 'instagram')" class="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-lg border border-gray-700 transition">
            📑 5 Focus Habits (Carousel)
          </button>
          <button onclick="setPrompt('The mysterious disappearance of the Flannan Isle lighthouse keepers', 'tiktok_reels')" class="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-lg border border-gray-700 transition">
            🎬 Flannan Mystery (Video Reel)
          </button>
          <button onclick="setPrompt('Ceramic matte black coffee tumbler aesthetic product mockup', 'pinterest')" class="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1.5 rounded-lg border border-gray-700 transition">
            🖼️ Coffee Tumbler (Image Pin)
          </button>
        </div>
      </div>
    </div>

    <!-- Right Live Result Panel -->
    <div class="lg:col-span-7 flex flex-col space-y-6">
      <div id="result-card" class="glass-card rounded-2xl p-6 shadow-xl flex-1 flex flex-col">
        <div class="flex items-center justify-between border-b border-gray-800 pb-4 mb-4">
          <h2 class="text-lg font-bold text-white flex items-center gap-2">
            <i class="fa-solid fa-brain text-purple-400"></i> Autonomous Decision & Output
          </h2>
          <span id="decision-badge" class="badge-fmt bg-gray-800 text-gray-400">Idle</span>
        </div>

        <!-- Initial Placeholder -->
        <div id="idle-placeholder" class="flex-1 flex flex-col items-center justify-center text-center p-8 space-y-3 text-gray-500">
          <i class="fa-solid fa-robot text-5xl text-gray-700"></i>
          <p class="text-sm">Enter a topic or click a test prompt on the left to watch the Autonomous Agent reason, decide format, and generate assets.</p>
        </div>

        <!-- Spinner Loading -->
        <div id="loading-state" class="hidden flex-1 flex flex-col items-center justify-center text-center p-8 space-y-4">
          <div class="w-12 h-12 border-4 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin"></div>
          <p class="text-sm font-semibold text-indigo-400 animate-pulse">Agent Reasoning & Dispatching Render Engine...</p>
        </div>

        <!-- Output Content -->
        <div id="output-content" class="hidden space-y-5">

          <!-- 1. VISUAL MEDIA VIEWER CONTAINER (PRIMARY OUTPUT) -->
          <div id="media-showcase" class="space-y-4">
            
            <!-- Image Showcase -->
            <div id="media-image-container" class="hidden">
              <div class="relative group rounded-2xl overflow-hidden border border-gray-700 bg-black/80 shadow-2xl p-2 flex items-center justify-center">
                <img id="preview-image" src="" alt="Generated Asset" class="max-h-[500px] w-auto rounded-xl object-contain shadow-lg border border-gray-800" />
              </div>
              <div class="flex flex-wrap items-center justify-between gap-3 mt-3">
                <div class="flex items-center gap-2">
                  <a id="btn-download-img" href="#" download class="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-bold transition flex items-center gap-2 shadow-lg shadow-indigo-600/30">
                    <i class="fa-solid fa-download"></i> Download Full Image
                  </a>
                  <a id="btn-open-img" href="#" target="_blank" class="px-3 py-2 bg-gray-800 hover:bg-gray-700 text-gray-300 rounded-xl text-xs font-semibold transition flex items-center gap-1.5 border border-gray-700">
                    <i class="fa-solid fa-up-right-from-square"></i> Open Full Res
                  </a>
                </div>
                <span id="image-meta" class="text-xs text-gray-400 font-mono bg-gray-900/80 px-2.5 py-1 rounded-lg border border-gray-800"></span>
              </div>
            </div>

            <!-- Video Showcase -->
            <div id="media-video-container" class="hidden">
              <div class="relative rounded-2xl overflow-hidden border border-gray-700 bg-black shadow-2xl p-2 flex items-center justify-center">
                <video id="preview-video" controls autoplay loop class="max-h-[480px] w-full rounded-xl object-contain shadow-lg">
                  Your browser does not support HTML5 video.
                </video>
              </div>
              <div class="flex flex-wrap items-center justify-between gap-3 mt-3">
                <a id="btn-download-vid" href="#" download class="px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-xs font-bold transition flex items-center gap-2 shadow-lg shadow-purple-600/30">
                  <i class="fa-solid fa-download"></i> Download Reel MP4
                </a>
                <span id="video-meta" class="text-xs text-purple-400 font-mono bg-purple-950/40 px-2.5 py-1 rounded-lg border border-purple-800/40">1080x1920 • 9:16 Shorts • Beast Impact Captions</span>
              </div>
            </div>

            <!-- Carousel Showcase -->
            <div id="media-carousel-container" class="hidden">
              <div class="relative rounded-2xl overflow-hidden border border-gray-700 bg-black/80 shadow-2xl p-3 flex flex-col items-center">
                <img id="carousel-slide-img" src="" alt="Slide Preview" class="max-h-[430px] w-auto rounded-xl object-contain shadow-lg border border-gray-800" />
                
                <!-- Slide Controls -->
                <div class="flex items-center justify-between w-full max-w-sm mt-3 px-2">
                  <button onclick="prevSlide()" class="px-3 py-1.5 bg-gray-800 hover:bg-gray-700 text-white rounded-lg text-xs font-bold transition flex items-center gap-1 border border-gray-700">
                    <i class="fa-solid fa-chevron-left"></i> Prev
                  </button>
                  <span id="carousel-indicator" class="text-xs font-bold text-gray-300">Slide 1 of 5</span>
                  <button onclick="nextSlide()" class="px-3 py-1.5 bg-gray-800 hover:bg-gray-700 text-white rounded-lg text-xs font-bold transition flex items-center gap-1 border border-gray-700">
                    Next <i class="fa-solid fa-chevron-right"></i>
                  </button>
                </div>

                <!-- Thumbnail Strip -->
                <div id="carousel-thumbnails" class="flex gap-2 mt-3 overflow-x-auto max-w-full pb-1 px-1"></div>
              </div>

              <div class="flex flex-wrap items-center justify-between gap-3 mt-3">
                <a id="btn-download-pdf" href="#" download class="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition flex items-center gap-2 shadow-lg shadow-blue-600/30">
                  <i class="fa-solid fa-file-pdf"></i> Download Multi-Slide PDF
                </a>
                <span class="text-xs text-blue-400 font-mono bg-blue-950/40 px-2.5 py-1 rounded-lg border border-blue-800/40">1080x1350 • 4:5 Swipeable Carousel</span>
              </div>
            </div>

          </div>

          <!-- 2. STRATEGY & REASONING CARD -->
          <div class="bg-gray-900/90 rounded-xl p-4 border border-gray-800 space-y-2">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold text-purple-400 uppercase tracking-wider">Autonomous Brain Reasoning</span>
              <span id="planner-brain" class="text-xs text-gray-400 font-mono"></span>
            </div>
            <p id="plan-reasoning" class="text-sm text-gray-300 leading-relaxed"></p>
          </div>

          <!-- 3. HOOK & SPECS -->
          <div class="grid grid-cols-2 gap-4 text-xs">
            <div class="bg-gray-900/60 p-3 rounded-lg border border-gray-800">
              <span class="text-gray-400 block mb-1">Headline Hook:</span>
              <p id="plan-hook" class="font-bold text-white text-sm"></p>
            </div>
            <div class="bg-gray-900/60 p-3 rounded-lg border border-gray-800">
              <span class="text-gray-400 block mb-1">Canvas Specs:</span>
              <p id="plan-specs" class="font-bold text-indigo-400 text-sm"></p>
            </div>
          </div>

          <!-- 4. VISUAL PROMPT -->
          <div class="bg-gray-900/50 p-3 rounded-lg border border-gray-800 text-xs">
            <span class="text-gray-400 block mb-1">Visual Generation Prompt:</span>
            <p id="plan-visual-prompt" class="font-mono text-gray-300 text-xs"></p>
          </div>

          <!-- 5. TECHNICAL MANIFEST ACCORDION -->
          <details class="border border-gray-800 rounded-xl p-3 bg-gray-900/40">
            <summary class="cursor-pointer text-xs font-semibold text-gray-400 hover:text-white flex items-center justify-between">
              <span class="flex items-center gap-2"><i class="fa-solid fa-code"></i> Inspect Raw Technical Manifest (JSON)</span>
              <i class="fa-solid fa-chevron-down text-xs"></i>
            </summary>
            <pre id="execution-json" class="mt-3 bg-gray-950 p-4 rounded-xl text-xs font-mono text-emerald-400 overflow-x-auto max-h-60 border border-gray-800/80"></pre>
          </details>
        </div>
      </div>
    </div>
  </main>

  <!-- Footer -->
  <footer class="border-t border-gray-800/80 bg-gray-900/30 px-6 py-4 text-center text-xs text-gray-500">
    OmniStu Autonomous Cloud Cluster • e2-standard-2 • Powered by Google Flow & Kokoro-TTS Architecture
  </footer>

  <script>
    const BASE_URL = window.location.pathname.replace(/\/$/, '');
    let currentSlides = [];
    let currentSlideIdx = 0;
    
    // Set dynamic health link
    window.addEventListener('DOMContentLoaded', () => {
      const hLink = document.getElementById('health-link');
      if (hLink) hLink.href = BASE_URL + '/health';
    });

    function setPrompt(txt, platform) {
      document.getElementById('input-text').value = txt;
      if (platform) document.getElementById('platform-select').value = platform;
    }

    function prevSlide() {
      if (currentSlides.length === 0) return;
      currentSlideIdx = (currentSlideIdx - 1 + currentSlides.length) % currentSlides.length;
      updateCarouselView();
    }

    function nextSlide() {
      if (currentSlides.length === 0) return;
      currentSlideIdx = (currentSlideIdx + 1) % currentSlides.length;
      updateCarouselView();
    }

    function goToSlide(idx) {
      currentSlideIdx = idx;
      updateCarouselView();
    }

    function updateCarouselView() {
      if (currentSlides.length === 0) return;
      document.getElementById('carousel-slide-img').src = currentSlides[currentSlideIdx];
      document.getElementById('carousel-indicator').innerText = `Slide ${currentSlideIdx + 1} of ${currentSlides.length}`;
      
      const thumbsContainer = document.getElementById('carousel-thumbnails');
      thumbsContainer.innerHTML = '';
      currentSlides.forEach((url, i) => {
        const thumb = document.createElement('img');
        thumb.src = url;
        thumb.className = `w-12 h-14 object-cover rounded-lg cursor-pointer border-2 transition ${i === currentSlideIdx ? 'border-blue-500 scale-105' : 'border-gray-800 opacity-60 hover:opacity-100'}`;
        thumb.onclick = () => goToSlide(i);
        thumbsContainer.appendChild(thumb);
      });
    }

    async function runGeneration() {
      const input = document.getElementById('input-text').value.trim();
      if (!input) return alert('Please enter a topic or prompt.');
      
      const platform = document.getElementById('platform-select').value || null;
      const audience = document.getElementById('audience-text').value.trim() || null;
      const execute = document.getElementById('exec-checkbox').checked;

      document.getElementById('idle-placeholder').classList.add('hidden');
      document.getElementById('output-content').classList.add('hidden');
      document.getElementById('loading-state').classList.remove('hidden');

      // Hide all media cards first
      document.getElementById('media-image-container').classList.add('hidden');
      document.getElementById('media-video-container').classList.add('hidden');
      document.getElementById('media-carousel-container').classList.add('hidden');

      try {
        const resp = await fetch(BASE_URL + '/api/v1/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ input, platform, audience, execute, dry_run: !execute })
        });
        const data = await resp.json();

        document.getElementById('loading-state').classList.add('hidden');
        document.getElementById('output-content').classList.remove('hidden');

        const plan = data.plan;
        const exec = data.execution || {};
        const fmt = (plan.chosen_format || '').toLowerCase();
        
        // Badge
        const badge = document.getElementById('decision-badge');
        badge.innerText = fmt.toUpperCase();
        badge.className = 'badge-fmt ' + (fmt === 'video' ? 'bg-red-500/20 text-red-400 border border-red-500/30' : fmt === 'carousel' ? 'bg-blue-500/20 text-blue-400 border border-blue-500/30' : 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30');

        // Strategy details
        document.getElementById('plan-reasoning').innerText = plan.reasoning;
        document.getElementById('plan-hook').innerText = plan.headline_hook;
        document.getElementById('plan-specs').innerText = `${plan.aspect_ratio || 'Adaptive'} • ${plan.art_style || 'Aesthetic'} • ${(plan.recommended_platforms || []).join(', ')}`;
        document.getElementById('planner-brain').innerText = plan.planner_engine || 'AI Director';
        document.getElementById('plan-visual-prompt').innerText = plan.visual_prompt || plan.headline_hook;

        // Render Media
        if (fmt === 'image' && exec.output_url) {
          const imgUrl = BASE_URL + '/' + exec.output_url.replace(/^\//, '');
          const imgEl = document.getElementById('preview-image');
          imgEl.src = imgUrl;
          document.getElementById('btn-download-img').href = imgUrl;
          document.getElementById('btn-open-img').href = imgUrl;
          document.getElementById('image-meta').innerText = `${exec.width || 1000}x${exec.height || 1500} • ${exec.provider || 'AI FLUX'}`;
          document.getElementById('media-image-container').classList.remove('hidden');
        } else if (fmt === 'video' && exec.output_url) {
          const vidUrl = BASE_URL + '/' + exec.output_url.replace(/^\//, '');
          const vidEl = document.getElementById('preview-video');
          vidEl.src = vidUrl;
          vidEl.load();
          document.getElementById('btn-download-vid').href = vidUrl;
          document.getElementById('media-video-container').classList.remove('hidden');
        } else if (fmt === 'carousel' && exec.slides && exec.slides.length > 0) {
          currentSlides = exec.slides.map(s => BASE_URL + '/' + s.replace(/^\//, ''));
          currentSlideIdx = 0;
          updateCarouselView();
          if (exec.pdf_url) {
            document.getElementById('btn-download-pdf').href = BASE_URL + '/' + exec.pdf_url.replace(/^\//, '');
            document.getElementById('btn-download-pdf').classList.remove('hidden');
          }
          document.getElementById('media-carousel-container').classList.remove('hidden');
        }

        // Raw manifest in details
        document.getElementById('execution-json').innerText = JSON.stringify(exec, null, 2);
      } catch (err) {
        document.getElementById('loading-state').classList.add('hidden');
        document.getElementById('idle-placeholder').classList.remove('hidden');
        alert('Generation failed: ' + err.message);
      }
    }
  </script>
</body>
</html>"""
    return HTMLResponse(content=html_content)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("omni_cloud_server:app", host="0.0.0.0", port=7860, reload=False)
