# YTAuto - Local Text-to-Video Animation Generator

YTAuto is a local web app for turning written sections into narrated animated MP4 videos.
It is designed to be free to run, self-hosted, and safe to publish publicly without exposing API keys.

## What It Does

1. Write or generate a video script split into sections.
2. Choose a narrator voice.
3. Generate voiceover audio with Edge TTS.
4. Render local stickman-style animation clips.
5. Assemble the clips and audio into a final MP4 using MoviePy/ffmpeg.
6. Download the generated video.

## Privacy and API Notes

The video rendering and final MP4 generation run locally on your machine.
LLM script generation is optional:

- `none`: disable LLM generation and write scripts manually.
- `gemini`: use Google Gemini with your own API key.
- `ollama`: use a local Ollama model.
- `openai_compatible`: use any provider with an OpenAI-compatible `/v1/chat/completions` API.

No API keys are committed to this repository. Create your own `backend/.env` from `backend/.env.example`.

## Setup

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env`.

Manual mode:

```env
LLM_PROVIDER=none
```

Gemini:

```env
LLM_PROVIDER=gemini
LLM_MODEL=gemini-1.5-flash
LLM_API_KEY=your_gemini_api_key_here
```

Ollama local:

```env
LLM_PROVIDER=ollama
LLM_MODEL=llama3.1
LLM_BASE_URL=http://localhost:11434
```

OpenAI-compatible provider:

```env
LLM_PROVIDER=openai_compatible
LLM_MODEL=your_model_name
LLM_API_KEY=your_provider_api_key
LLM_BASE_URL=https://api.your-provider.com/v1
```

Run the backend:

```bash
uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

## API Endpoints

- `POST /api/create-job`: create a job from a manually written script.
- `POST /api/generate-script`: generate a script using the configured LLM provider.
- `POST /api/generate-video`: start the voiceover, animation, and video assembly pipeline.
- `GET /api/job/{job_id}`: check generation progress.
- `GET /api/download/{job_id}`: download the generated MP4.

## Public Repo Safety

Before pushing to GitHub:

- Keep `backend/.env` private.
- Commit `backend/.env.example`.
- Do not commit `backend/outputs/`.
- Do not commit generated `.mp4` or `.mp3` files.
