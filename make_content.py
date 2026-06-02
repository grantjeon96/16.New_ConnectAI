#!/usr/bin/env python3
import os
import sys
import json
import re
import urllib.parse
import shutil
import subprocess
from pathlib import Path

# Try to import requests and gTTS
try:
    import requests
    from gtts import gTTS
except ImportError:
    print("❌ 필수 라이브러리가 설치되지 않았습니다.")
    print("   설치 방법: pip3 install -r requirements.txt")
    sys.exit(1)

HOME = os.path.expanduser("~")
BRAIN_DIR = os.path.join(HOME, ".connect-ai-brain")
OUTPUT_DIR = Path("output")

def load_gemini_key():
    """Load Gemini API Key from environment variable or Connect AI config.md."""
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ.get("GEMINI_API_KEY")
    
    # Fallback to Connect AI business config
    config_path = os.path.join(BRAIN_DIR, "_company", "_agents", "business", "config.md")
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                for line in f:
                    if "GEMINI_API_KEY" in line:
                        parts = line.split(":", 1)
                        if len(parts) > 1:
                            key = parts[1].strip()
                            if key:
                                return key
        except Exception:
            pass
    return None

def call_gemini(api_key, system_instruction, prompt_text):
    """Call Gemini API using REST endpoint."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    
    payload = {
        "contents": [{
            "parts": [{
                "text": prompt_text
            }]
        }],
        "systemInstruction": {
            "parts": [{
                "text": system_instruction
            }]
        },
        "generationConfig": {
            "temperature": 0.2
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        res_data = response.json()
        return res_data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        print(f"❌ Gemini API 호출 중 오류 발생: {e}")
        sys.exit(1)

def run_research(api_key, topic):
    """Stage 1: Researcher agent searches and organizes the information."""
    print("🔍 [에이전트 1 - 연구원] 주제에 대한 정보 탐색 및 핵심 내용 요약 중...")
    system_instruction = (
        "You are an expert financial researcher specializing in retirement planning and pensions for Korean middle-aged workers. "
        "Provide a comprehensive, accurate summary of the importance and precautions of DC (Defined Contribution) retirement pension management. "
        "Highlight the differences between DB and DC, core investment strategies, tax benefits, and major pitfalls to avoid. "
        "Write the report in detailed, professional Korean."
    )
    prompt = f"주제: {topic}\n중장년 은퇴 예정자 관점에서 DC형 퇴직연금을 반드시 스스로 운용해야 하는 이유와 구체적인 주의점을 일목요연하게 리서치 보고서로 작성해줘."
    
    research_result = call_gemini(api_key, system_instruction, prompt)
    print("✅ 연구 자료 조사 완료!")
    return research_result

def design_scenes(api_key, research_content):
    """Stage 2: Scene Designer & Scriptwriter designs 5 distinct scenes with images and narration."""
    print("🎨 [에이전트 2 & 3 - 장면 기획 및 작가] 리서치를 바탕으로 5개 장면 대본 및 이미지 프롬프트 기획 중...")
    
    system_instruction = (
        "You are a professional video director and persuasive scriptwriter for YouTube Shorts. "
        "Based on the provided research, design exactly 5 sequential scenes for a 50-60 second video. "
        "The overall story and narration MUST follow the OREO (Opinion-Reason-Example-Opinion) framework to be highly logical, persuasive, and professional. "
        "Since the narration will be read at 1.5x speed, the text needs to be longer to fill the time. "
        "For each scene, write around 50-70 Korean words (roughly 3-4 rich sentences), providing detailed logic, clear numbers, and vivid explanations rather than brief summaries.\n\n"
        "Avoid sounding pushy, demanding, or condescending (like a parent nagging a child). Instead, build credibility using data-driven arguments, logic, and concrete examples.\n\n"
        "Strictly structure the 5 scenes as follows:\n"
        "- Scene 1 (Opinion): State the core thesis - middle-aged pre-retirees must actively manage their DC pension, not leave it neglected.\n"
        "- Scene 2 (Reason): Give a logical reason - leaving it in principal-guaranteed products means losing to inflation and missing compounding.\n"
        "- Scene 3 (Example): Provide a concrete example/data - compare a 1% rate bank deposit vs. a 5% diversified portfolio (TDF/funds) over 10 years, highlighting the massive difference in retirement wealth.\n"
        "- Scene 4 (Strategy/Action): Explain the strategy - diversify assets using Target Date Funds (TDF) matching the retirement life cycle.\n"
        "- Scene 5 (Opinion Restated/Call to Action): Reiterate the thesis and urge them to log in and review their DC account today to start managing it.\n\n"
        "For each scene, you must provide:\n"
        "1. title: A short, compelling Korean title (no generic titles).\n"
        "2. narration: A logical, detailed, and highly convincing Korean narration script (around 50-70 words per scene, roughly 3-4 natural sentences. Use polite spoken Korean like 해요체 or 하십시오체. Make it rich and professional, never sound pushy).\n"
        "3. visual_prompt: A detailed English image generation prompt (photography/illustration style, vertical 9:16 layout, warm tone, realistic) matching the scene's message.\n\n"
        "You MUST return the output as a valid JSON array of objects. Example format:\n"
        "[\n"
        "  {\n"
        "    \"scene_number\": 1,\n"
        "    \"title\": \"제목\",\n"
        "    \"narration\": \"한국어 대사...\",\n"
        "    \"visual_prompt\": \"Detailed English image prompt...\"\n"
        "  }\n"
        "]\n"
        "Do not include any conversational text, only the JSON block enclosed in ```json and ```."
    )
    
    prompt = f"다음 연구 결과를 바탕으로 60초 유튜브 숏츠에 적합한 5개 장면의 대본과 이미지 생성 프롬프트를 JSON 포맷으로 작성해줘:\n\n{research_content}"
    
    scenes_text = call_gemini(api_key, system_instruction, prompt)
    
    # Extract JSON block
    match = re.search(r"```json\s*(.*?)\s*```", scenes_text, re.DOTALL)
    if match:
        json_str = match.group(1).strip()
    else:
        json_str = scenes_text.strip()
        
    try:
        scenes = json.loads(json_str)
        print("✅ 5개 장면 기획 및 대본 추출 성공!")
        return scenes
    except Exception as e:
        print(f"❌ JSON 파싱 실패: {e}")
        print("원시 출력 데이터:")
        print(scenes_text)
        sys.exit(1)

def download_image_with_fallback(prompt, image_filename, seed):
    """Download image with fallback mechanisms (Pollinations -> Lorem Flickr -> Picsum)."""
    # 1. Attempt Pollinations.ai (AI Generated)
    try:
        encoded_prompt = urllib.parse.quote(prompt)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1080&height=1920&nologo=true&seed={seed}"
        
        # Using a timeout of 15s (AI generation usually takes 8-9s; if longer, it's likely to fail or be rate-limited)
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        with open(image_filename, "wb") as f:
            f.write(response.content)
        print(f"  ✓ 이미지 다운로드 완료 (AI 생성): {image_filename}")
        return True
    except Exception as e:
        print(f"  ⚠️ AI 이미지 생성 실패 (시드 {seed}): {e}")
        
    # 2. First Fallback: Lorem Flickr (Stock photo matching keywords)
    fallback_keywords = "finance,retirement,office,korea"
    try:
        url = f"https://loremflickr.com/1080/1920/{fallback_keywords}/all?lock={seed}"
        print(f"  🔄 대체 이미지 다운로드 시도 중 (Lorem Flickr): {url}")
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        with open(image_filename, "wb") as f:
            f.write(response.content)
        print(f"  ✓ 대체 이미지 다운로드 완료 (Lorem Flickr): {image_filename}")
        return True
    except Exception as e:
        print(f"  ⚠️ Lorem Flickr 다운로드 실패: {e}")
        
    # 3. Second Fallback: Picsum Photos (Random photo of correct size)
    try:
        url = f"https://picsum.photos/1080/1920?random={seed}"
        print(f"  🔄 최종 대체 이미지 다운로드 시도 중 (Picsum): {url}")
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        with open(image_filename, "wb") as f:
            f.write(response.content)
        print(f"  ✓ 최종 대체 이미지 다운로드 완료 (Picsum): {image_filename}")
        return True
    except Exception as e:
        print(f"  ✗ 모든 이미지 다운로드 채널 실패: {e}")
        return False

def generate_assets(scenes):
    """Stage 4 & 5: Generate TTS voice files and download AI-generated images."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    print("\n🔊 [에이전트 4 - 말하는 에이전트] 대본 기반 한국어 TTS 음성 생성 중...")
    print("🖼️ [에이전트 5 - 이미지 생성 에이전트] AI 이미지 수집 및 대체 대비 중...")
    
    for scene in scenes:
        num = scene["scene_number"]
        narration = scene["narration"]
        prompt = scene["visual_prompt"]
        
        print(f"\n🎬 장면 {num} 처리 중...")
        
        # 1. Generate TTS (using gTTS)
        audio_filename = OUTPUT_DIR / f"scene_{num}.mp3"
        try:
            tts = gTTS(text=narration, lang='ko')
            tts.save(str(audio_filename))
            print(f"  ✓ 음성 저장 완료: {audio_filename}")
        except Exception as e:
            print(f"  ✗ 음성 생성 실패 (장면 {num}): {e}")
            
        # 2. Download Image (using Pollinations.ai with Fallback)
        image_filename = OUTPUT_DIR / f"scene_{num}.png"
        success = download_image_with_fallback(prompt, image_filename, num * 42)
        if not success:
            print(f"  ✗ 이미지 생성 실패 (장면 {num})")

def create_web_player(scenes):
    """Stage 6: Create interactive HTML slideshow player."""
    print("\n💻 [에이전트 6 - 개발자] 웹 프리뷰 플레이어 (index.html) 빌드 중...")
    
    # Format scene data for JavaScript
    js_scenes = json.dumps(scenes, ensure_ascii=False, indent=2)
    
    html_content = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>퇴직금 DC형 운용 전략 - 유튜브 숏츠 프리뷰</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Pretendard:wght@400;600;800&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Pretendard', sans-serif;
            background: radial-gradient(circle at center, #1e293b, #0f172a);
        }}
        .glass-panel {{
            background: rgba(30, 41, 59, 0.7);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }}
    </style>
</head>
<body class="min-h-screen flex flex-col items-center justify-center p-4 text-white">

    <div class="max-w-4xl w-full flex flex-col md:flex-row gap-6 glass-panel p-6 rounded-2xl shadow-2xl">
        <!-- 9:16 Video Preview -->
        <div class="relative w-full md:w-[360px] aspect-[9/16] bg-black rounded-xl overflow-hidden border border-slate-700 shadow-lg flex-shrink-0 mx-auto">
            <img id="video-image" class="w-full h-full object-cover transition-opacity duration-500 ease-in-out" src="scene_1.png" alt="Scene Image">
            
            <!-- Safe Zone Overlay (Subtitles) -->
            <div class="absolute bottom-24 left-4 right-4 text-center px-4 py-3 bg-black/60 backdrop-blur-md rounded-lg border border-white/10">
                <p id="video-subtitle" class="text-sm font-semibold leading-relaxed text-amber-300">화면 자막 및 대본이 출력됩니다.</p>
            </div>
            
            <!-- Safe Zone Header -->
            <div class="absolute top-4 left-4 right-4 flex justify-between items-center bg-black/40 p-2 rounded backdrop-blur-sm">
                <span class="text-xs bg-red-600 px-2 py-0.5 rounded font-bold">PREVIEW</span>
                <span id="scene-counter" class="text-xs font-semibold">1 / 5</span>
            </div>
        </div>

        <!-- Controls & Information -->
        <div class="flex-grow flex flex-col justify-between py-2">
            <div>
                <h1 class="text-2xl font-extrabold mb-1 bg-gradient-to-r from-amber-400 to-orange-500 bg-clip-text text-transparent">
                    퇴직금 DC형 운용의 중요성과 주의점
                </h1>
                <p class="text-xs text-slate-400 mb-4">멀티 에이전트 협업으로 자동 완성된 쇼츠 미리보기 플레이어</p>
                
                <!-- Timeline/Progress Tracker -->
                <div class="space-y-3 mb-6">
                    <h2 class="text-sm font-bold text-slate-300">장면 구성안</h2>
                    <div id="scene-list" class="space-y-2">
                        <!-- Dynamic content filled by JS -->
                    </div>
                </div>
            </div>

            <!-- Controller Bar -->
            <div class="border-t border-slate-700/60 pt-4">
                <div class="flex items-center justify-between mb-3">
                    <button id="btn-play" class="bg-amber-500 hover:bg-amber-600 active:scale-95 text-slate-950 font-bold px-6 py-2.5 rounded-full flex items-center gap-2 transition-all">
                        <span>▶ 재생 시작</span>
                    </button>
                    <span id="duration-info" class="text-xs text-slate-400">대기 중...</span>
                </div>
                
                <!-- Main Progress Bar -->
                <div class="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                    <div id="progress-bar" class="w-0 h-full bg-amber-400 transition-all duration-300"></div>
                </div>
            </div>
        </div>
    </div>

    <!-- Hidden Audio Player -->
    <audio id="audio-player" class="hidden"></audio>

    <script>
        const scenes = {js_scenes};
        let currentIdx = 0;
        let isPlaying = false;
        
        const audioPlayer = document.getElementById('audio-player');
        const videoImage = document.getElementById('video-image');
        const videoSubtitle = document.getElementById('video-subtitle');
        const sceneCounter = document.getElementById('scene-counter');
        const sceneList = document.getElementById('scene-list');
        const btnPlay = document.getElementById('btn-play');
        const progressBar = document.getElementById('progress-bar');
        const durationInfo = document.getElementById('duration-info');

        // Render scene menu list
        function renderSceneList() {{
            sceneList.innerHTML = scenes.map((s, idx) => `
                <div onclick="selectScene(${{idx}})" class="flex items-center gap-3 p-2 rounded-lg cursor-pointer transition-all ${{idx === currentIdx ? 'bg-amber-500/10 border border-amber-500/30' : 'bg-slate-800/40 hover:bg-slate-800/80 border border-transparent'}}">
                    <span class="w-6 h-6 rounded-full bg-slate-700 text-xs flex items-center justify-center font-bold ${{idx === currentIdx ? 'text-amber-400 bg-amber-500/20' : ''}}">
                        ${{s.scene_number}}
                    </span>
                    <div class="flex-grow">
                        <p class="text-xs font-semibold text-slate-200">${{s.title}}</p>
                        <p class="text-[10px] text-slate-400 truncate max-w-[320px]">${{s.narration}}</p>
                    </div>
                </div>
            `).join('');
        }}

        function updateSceneView() {{
            const currentScene = scenes[currentIdx];
            videoImage.src = `scene_${{currentScene.scene_number}}.png`;
            videoSubtitle.innerText = currentScene.narration;
            sceneCounter.innerText = `${{currentIdx + 1}} / ${{scenes.length}}`;
            
            // Highlight active scene in the list
            renderSceneList();
            
            // Progress Bar
            const percent = ((currentIdx) / scenes.length) * 100;
            progressBar.style.width = `${{percent}}%`;
        }}

        function selectScene(idx) {{
            currentIdx = idx;
            updateSceneView();
            if (isPlaying) {{
                playCurrentScene();
            }}
        }}

        function playCurrentScene() {{
            const scene = scenes[currentIdx];
            audioPlayer.src = `scene_${{scene.scene_number}}.mp3`;
            audioPlayer.defaultPlaybackRate = 1.5;
            audioPlayer.play();
            audioPlayer.playbackRate = 1.5;
            durationInfo.innerText = `장면 ${{scene.scene_number}} 나레이션 출력 중...`;
        }}

        audioPlayer.onplay = () => {{
            audioPlayer.playbackRate = 1.5;
        }};

        audioPlayer.onended = () => {{
            if (currentIdx < scenes.length - 1) {{
                currentIdx++;
                updateSceneView();
                playCurrentScene();
            }} else {{
                // Finished
                isPlaying = false;
                btnPlay.innerText = "▶ 다시 재생";
                progressBar.style.width = "100%";
                durationInfo.innerText = "콘텐츠 재생 완료";
            }}
        }};

        btnPlay.onclick = () => {{
            if (isPlaying) {{
                audioPlayer.pause();
                isPlaying = false;
                btnPlay.innerText = "▶ 재생 재개";
            }} else {{
                isPlaying = true;
                btnPlay.innerText = "⏸ 일시 정지";
                if (currentIdx >= scenes.length - 1) {{
                    currentIdx = 0; // restart
                }}
                updateSceneView();
                playCurrentScene();
            }}
        }};

        // Init
        updateSceneView();
    </script>
</body>
</html>
"""
    
    html_path = OUTPUT_DIR / "index.html"
    try:
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"✅ 웹 프리뷰 플레이어가 준비되었습니다: {html_path}")
    except Exception as e:
        print(f"❌ index.html 생성 실패: {e}")

def check_and_compile_video():
    """Stage 7 (Optional): If ffmpeg is installed, compile MP4 video."""
    if not shutil.which("ffmpeg"):
        print("\n💡 [알림] 시스템에 ffmpeg가 없어 자동 동영상 인코딩은 건너뜁니다.")
        print("   ✓ 대신 'output/index.html'을 웹 브라우저에서 실행해 바로 미리볼 수 있습니다!")
        print("   ✓ 향후 'brew install ffmpeg' 등으로 설치하면 아래 명령어로 비디오 빌드가 가능합니다.")
        return
        
    print("\n🎬 [에이전트 7 - 에디터] ffmpeg를 감지했습니다. MP4 동영상 파일 합성 중...")
    
    # Compile each scene first
    compiled_scenes = []
    for i in range(1, 6):
        img = OUTPUT_DIR / f"scene_{i}.png"
        audio = OUTPUT_DIR / f"scene_{i}.mp3"
        scene_mp4 = OUTPUT_DIR / f"scene_{i}_temp.mp4"
        
        # Build command: loop image, fit shortest audio (sped up to 1.5x speed)
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(img),
            "-i", str(audio),
            "-filter:a", "atempo=1.5",
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            str(scene_mp4)
        ]
        
        proc = subprocess.run(cmd, capture_output=True)
        if proc.returncode == 0:
            compiled_scenes.append(scene_mp4)
            print(f"  ✓ 장면 {i} 비디오 빌드 완료")
        else:
            print(f"  ✗ 장면 {i} 비디오 빌드 실패")
            return
            
    # Concatenate compiled scenes
    if len(compiled_scenes) == 5:
        concat_list_file = OUTPUT_DIR / "concat_list.txt"
        with open(concat_list_file, "w", encoding="utf-8") as f:
            for scene_file in compiled_scenes:
                f.write(f"file '{scene_file.name}'\n")
                
        final_mp4 = OUTPUT_DIR / "final_content.mp4"
        concat_cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_list_file),
            "-c", "copy",
            str(final_mp4)
        ]
        
        proc = subprocess.run(concat_cmd, capture_output=True)
        
        # Cleanup temp scene files
        for scene_file in compiled_scenes:
            os.remove(scene_file)
        os.remove(concat_list_file)
        
        if proc.returncode == 0:
            print(f"\n==============================================")
            print(f"🎉 성공! 유튜브 숏츠 비디오 인코딩 완료!")
            print(f"📂 동영상 저장 경로: {final_mp4}")
            print(f"==============================================")
        else:
            print("✗ 최종 영상 병합 중 오류 발생.")

def main():
    print("🚀 멀티 에이전트 협업 유튜브 쇼츠 빌드 엔진을 가동합니다.\n")
    
    api_key = load_gemini_key()
    if not api_key:
        print("❌ Gemini API Key를 찾을 수 없습니다.")
        print("   자신의 `business/config.md` 파일에 GEMINI_API_KEY가 적혀있거나,")
        print("   환경변수 `GEMINI_API_KEY`가 로드되어야 합니다.")
        sys.exit(1)
        
    topic = "퇴직을 앞둔 중장년을 위한 퇴직금 DC운용의 중요성과 주의점"
    
    # Step 1: Research
    research_content = run_research(api_key, topic)
    
    # Step 2 & 3: Scene designs & Narration scripts
    scenes = design_scenes(api_key, research_content)
    
    # Step 4 & 5: TTS audio & Pollinations image downloads
    generate_assets(scenes)
    
    # Step 6: Create HTML Slideshow
    create_web_player(scenes)
    
    # Step 7: Optional ffmpeg compile
    check_and_compile_video()

if __name__ == "__main__":
    main()
