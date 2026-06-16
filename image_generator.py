import os
import httpx
import asyncio
from dotenv import load_dotenv

load_dotenv()

PEXELS_API_KEY = os.environ.get("PEXELS_API_KEY", "")
PEXELS_SEARCH = "https://api.pexels.com/v1/search"

# Extract first ~8 meaningful words from the AI prompt to use as Pexels search query
def prompt_to_query(prompt: str) -> str:
    stop_words = {"a", "an", "the", "of", "in", "on", "at", "for", "with",
                  "and", "or", "but", "to", "from", "by", "as", "is", "are",
                  "was", "were", "be", "been", "high", "quality", "cinematic",
                  "dramatic", "lighting", "style", "realistic", "detailed"}
    words = [w.strip(",.;:\"'()") for w in prompt.split()]
    keywords = [w for w in words if w.lower() not in stop_words and len(w) > 2]
    return " ".join(keywords[:6])


async def generate_image(prompt: str, template: str, output_path: str,
                         width: int = 1920, height: int = 1080) -> str:
    query = prompt_to_query(prompt)

    headers = {"Authorization": PEXELS_API_KEY}
    params = {"query": query, "per_page": 1, "orientation": "landscape",
              "size": "large"}

    async with httpx.AsyncClient(timeout=30.0) as client:
        res = await client.get(PEXELS_SEARCH, headers=headers, params=params)
        res.raise_for_status()
        data = res.json()

        photos = data.get("photos", [])
        if not photos:
            # Fallback to generic search if specific query returns nothing
            params["query"] = query.split()[0] if query else "abstract"
            res = await client.get(PEXELS_SEARCH, headers=headers, params=params)
            res.raise_for_status()
            data = res.json()
            photos = data.get("photos", [])

        if not photos:
            raise ValueError(f"No Pexels photos found for: {query}")

        # Get largest available size
        src = photos[0]["src"]
        img_url = src.get("original") or src.get("large2x") or src.get("large")

        img_res = await client.get(img_url, timeout=60.0)
        img_res.raise_for_status()

    with open(output_path, "wb") as f:
        f.write(img_res.content)

    return output_path


async def generate_images_for_sections(sections: list, template: str, job_dir: str) -> list:
    paths = []
    for i, section in enumerate(sections):
        path = os.path.join(job_dir, f"image_{i:03d}.jpg")
        paths.append(path)
        await generate_image(section["image_prompt"], template, path)
        await asyncio.sleep(0.3)  # gentle pacing

    return paths
