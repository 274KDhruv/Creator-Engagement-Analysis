import os
import base64
import json
import requests
from openai import AzureOpenAI

# === Azure OpenAI Configuration ===
endpoint = "https://vedan-mdkp7p2n-eastus2.cognitiveservices.azure.com/"
api_key = ""  # 🔑 Replace with your Azure OpenAI key
api_version = "2024-12-01-preview"
deployment = "gpt-4o"

client = AzureOpenAI(
    api_key=api_key,
    api_version=api_version,
    azure_endpoint=endpoint
)

# === Updated Prompt for Analysis ===
prompt = """
Analyze this thumbnail image and determine the likely content category.

Choose from these categories: vlog, tutorial, dance, comedy, fashion, food, gaming, fitness, reaction, news, education, other

You MUST respond with ONLY valid JSON in this exact format:
{
  "category": "category_name",
  "confidence_score": 0.8,
  "brief_reason": "explanation in max 2 lines"
}

Do not include any other text, explanations, or formatting. Only return the JSON object.
"""

# === Load reels data ===
with open("/Users/bhargavdesai/Desktop/MaxFluence AI/creator_data.json", "r") as f:
    data = json.load(f)

reels = data.get("recent_reels", [])
video_reels = [r for r in reels if r.get("media_type") == "VIDEO"]

# Ensure views exists
for r in video_reels:
    r["views"] = r.get("views", 0)

# Sort reels by views
sorted_by_views = sorted(video_reels, key=lambda r: r["views"], reverse=True)
top_3_videos = sorted_by_views[:3]
least_2_videos = sorted_by_views[-2:]

# === Helper function to extract reel info ===
def extract_reel_data(reel):
    return {
        "id": reel.get("id"),
        "likes": reel.get("likes"),
        "views": reel.get("views"),
        "comments": reel.get("comments"),
        "caption": reel.get("caption"),
        "timestamp": reel.get("timestamp"),
        "thumbnail_url": reel.get("thumbnail_url") or reel.get("media_url")
    }

# === Thumbnail Analysis Function ===
def analyze_thumbnails(reels_list):
    analyzed = []
    for reel in reels_list:
        thumbnail_url = reel.get("thumbnail_url")
        if not thumbnail_url:
            analyzed.append({**reel, "thumbnail_insights": {
                "category": "error",
                "confidence_score": 0.0,
                "brief_reason": "Missing thumbnail"
            }})
            continue

        try:
            # Download image
            response = requests.get(thumbnail_url)
            if response.status_code != 200:
                raise Exception(f"Failed to download thumbnail from {thumbnail_url}")

            base64_image = base64.b64encode(response.content).decode("utf-8")

            # GPT-4o call
            gpt_response = client.chat.completions.create(
                model=deployment,
                messages=[
                    {"role": "system", "content": "You are a JSON-only response bot. Analyze images and return only valid JSON with no additional text or formatting."},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                        ]
                    }
                ],
                max_tokens=200,
                temperature=0.1
            )

            result = gpt_response.choices[0].message.content.strip()

            # Clean markdown if needed
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0].strip()
            elif "```" in result:
                result = result.split("```")[1].split("```")[0].strip()

            thumbnail_insights = json.loads(result)

            # Validate
            required_keys = ["category", "confidence_score", "brief_reason"]
            if not all(k in thumbnail_insights for k in required_keys):
                raise ValueError("Missing required keys")

        except Exception as e:
            thumbnail_insights = {
                "category": "error",
                "confidence_score": 0.0,
                "brief_reason": f"Processing failed: {str(e)[:50]}..."
            }

        analyzed.append({**reel, "thumbnail_insights": thumbnail_insights})

    return analyzed

# Process both sets
output_data = {
    "top_3_reels": analyze_thumbnails([extract_reel_data(r) for r in top_3_videos]),
    "least_2_reels": analyze_thumbnails([extract_reel_data(r) for r in least_2_videos])
}

# Save final output
output_path = "/Users/bhargavdesai/Desktop/MaxFluence AI/reels_with_insights.json"
with open(output_path, "w") as out:
    json.dump(output_data, out, indent=4)

print(f"✅ Top 3 and least 2 reels with thumbnail insights saved to {output_path}")