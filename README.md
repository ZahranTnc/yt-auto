# YTAuto — Free YouTube Video Generator

Generate long-form YouTube videos automatically using 100% free services.

## Free services used
- **Script**: Google Gemini API free tier (gemini-1.5-flash)
- **Images**: Pollinations.ai (no auth, no cost)
- **Voiceover**: edge-tts (Microsoft Edge TTS, no auth, no cost)
- **Video assembly**: MoviePy + ffmpeg (local, free)

## Setup

### 1. Get a free Gemini API key
Go to https://aistudio.google.com/apikey and create a free key.

### 2. Install Python dependencies
```
cd backend
pip install -r requirements.txt
```

### 3. Configure your key
```
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here
```

### 4. Install frontend dependencies
```
cd frontend
npm install
```

## Running

Open two terminals:

**Terminal 1 — Backend:**
```
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```
cd frontend
npm run dev
```

Open http://localhost:3000

## Pipeline

1. Pick a template (POV Ranking / Historical / Story)
2. Enter your topic + number of sections + narrator voice
3. Gemini generates the full script with section labels, narration, and image prompts
4. Review and edit the script
5. Click Generate — the system:
   - Generates voiceover per section (edge-tts, free)
   - Generates an AI image per section (Pollinations.ai, free)
   - Applies Ken Burns zoom/pan effect to each image
   - Stitches everything into a final MP4
6. Download your MP4

## Estimated times
- 6 sections: ~3-5 minutes to generate
- 10 sections: ~6-9 minutes to generate
(Image generation is the bottleneck — Pollinations.ai is free but not instant)
