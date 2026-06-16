# Ranking Video Generator

A local text-to-video animation prototype for creating ranking-style videos.

This project turns user-written ranked sections into narrated animated MP4 videos using a local web interface. It was built as an AI-assisted product experiment to explore a free, self-hosted workflow for generating simple ranking videos without relying on paid video-generation platforms.

## Project Status

Functional prototype.

This is not a finished production app. The codebase was developed with heavy AI coding assistance, while the product idea, workflow direction, API setup, testing, and public repo preparation were handled manually.

## Features

- Manual script input for ranking-style video sections
- Narrator voice selection
- Edge TTS voiceover generation
- Local stickman-style animation rendering
- MP4 assembly with MoviePy and ffmpeg
- Generation progress tracking
- MP4 download
- Optional LLM script generation through configurable providers

## Tech Stack

- Frontend: Next.js, React, TypeScript, Tailwind CSS
- Backend: FastAPI, Python
- Voiceover: Edge TTS
- Video processing: MoviePy, ffmpeg
- Optional LLM providers: Gemini, Ollama, or OpenAI-compatible APIs

## Privacy and API Notes

Video rendering and MP4 generation run locally on your machine.

LLM script generation is optional:

- `none`: disable LLM generation and write scripts manually in the UI
- `gemini`: use Google Gemini with your own API key
- `ollama`: use a local Ollama model
- `openai_compatible`: use any provider with an OpenAI-compatible `/v1/chat/completions` API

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

## How It Works

1. Write a title and ranked video sections.
2. Choose a narrator voice.
3. Start video generation.
4. The backend generates voiceover audio for each section.
5. The animation service renders one animated clip per section.
6. MoviePy assembles the clips and audio into a final MP4.
7. Download the generated video.

## API Endpoints

- `POST /api/create-job`: create a job from a manually written script
- `POST /api/generate-script`: generate a script using the configured LLM provider
- `POST /api/generate-video`: start the voiceover, animation, and video assembly pipeline
- `GET /api/job/{job_id}`: check generation progress
- `GET /api/download/{job_id}`: download the generated MP4

## Public Repo Safety

Before pushing to GitHub:

- Keep `backend/.env` private
- Commit `backend/.env.example`
- Do not commit `backend/outputs/`
- Do not commit generated `.mp4` or `.mp3` files
- Do not commit `node_modules/` or `.next/`
