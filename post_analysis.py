import os
import base64
import json
import requests
from openai import AzureOpenAI

# === Azure OpenAI Configuration ===
endpoint = "https://vedan-mdkp7p2n-eastus2.cognitiveservices.azure.com/"
api_key = ""  # 🔑 Replace with your Azure OpenAI key
api_version = "2024-12-01-preview"
deployment_id = "gpt-4o"  # Ensure this matches your deployment name

client = AzureOpenAI(
    api_key=api_key,
    api_version=api_version,
    azure_endpoint=endpoint
)

# Prompt templates for top and bottom posts
prompt_top = """
Analyze this image along with its Instagram caption and additional context, then explain in max 2 sentences the specific visual features or elements and contextual factors that likely drive its popularity or engagement on social media.

Focus on actionable points such as:
- presence and number of faces, emotions, or expressions
- vivid colors or lighting quality
- composition and clarity
- visible actions or trends
- style or setting that attracts viewers
- how the caption and context enhance engagement

Be concise, concrete, and specific. Do NOT give vague or generic descriptions.

Please respond with ONLY the brief explanation text (no JSON, no formatting, no additional text).
"""

prompt_bottom = """
Analyze this image along with its Instagram caption and additional context, then explain in max 2 sentences specific visual or contextual reasons that might explain why this post had lower likes or engagement relative to others.

Consider aspects such as:
- lack of faces, emotions, or expressions
- dull or poor lighting and colors
- confusing or cluttered composition
- absence of visible actions or trends
- unappealing style or setting
- how the caption or context might reduce engagement

Be concise, concrete, and specific. Do NOT give vague or generic descriptions.

Please respond with ONLY the brief explanation text (no JSON, no formatting, no additional text).
"""

def analyze_image_with_openai(image_url: str, caption: str, additional_context: str, prompt_template: str) -> str:
    print(f"Starting analysis for image: {image_url}")
    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        print(f"Image downloaded successfully: {image_url}")

        base64_image = base64.b64encode(response.content).decode("utf-8")
        messages = [
            {"role": "system", "content": "You are a helpful assistant providing only a concise explanation."},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt_template},
                    {"type": "text", "text": f"Caption: \"{caption}\"" if caption else "Caption: (none)"},
                    {"type": "text", "text": f"Additional context: \"{additional_context}\"" if additional_context else "Additional context: (none)"},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                ]
            }
        ]

        print(f"Sending image, caption, and context to OpenAI for analysis: {image_url}")
        completion = client.chat.completions.create(
            model=deployment_id,
            messages=messages,
            max_tokens=150,
            temperature=0.1
        )

        content = completion.choices[0].message.content.strip()
        print(f"Received analysis for image: {image_url}")
        return content

    except Exception as ex:
        print(f"Error analyzing image from {image_url}: {ex}")
        return "Analysis failed or no insight available."

if __name__ == "__main__":
    input_json_path = "top_bottom_posts.json"  # JSON with separate keys: "top_3_posts" and "bottom_2_posts"
    output_json_path = "top_bottom_posts_with_insights.json"

    print(f"Loading posts from {input_json_path} ...")
    try:
        with open(input_json_path, "r") as f:
            data = json.load(f)
        top_posts = data.get("top_3_posts", [])
        bottom_posts = data.get("bottom_2_posts", [])
        print(f"Loaded {len(top_posts)} top posts and {len(bottom_posts)} bottom posts for analysis.")
    except Exception as e:
        print(f"Failed to load posts JSON: {e}")
        exit(1)

    enriched_posts = []

    def process_posts(posts, is_top: bool):
        results = []
        for idx, post in enumerate(posts, start=1):
            post_id = post.get("post_id")
            caption = post.get("caption", "")
            additional_context = post.get("additional_context", "")
            print(f"\nProcessing {'top' if is_top else 'bottom'} post {idx}/{len(posts)} - ID: {post_id}")

            # Select appropriate prompt
            prompt_template = prompt_top if is_top else prompt_bottom

            # Extract media URLs, limit carousel to first 3 images
            if "media_url" in post:
                urls = [post["media_url"]]
                print(f"Single media URL found.")
            elif "carousel" in post:
                urls = [c["media_url"] for c in post["carousel"][:3] if c["media_type"] == "IMAGE"]
                print(f"Carousel with {len(urls)} images (limited to first 3).")
            else:
                print(f"No media URLs found for post ID: {post_id}. Skipping.")
                urls = []

            images_insights = []
            for img_idx, url in enumerate(urls, start=1):
                print(f"Analyzing image {img_idx}/{len(urls)} at URL: {url}")
                reason = analyze_image_with_openai(url, caption, additional_context, prompt_template)
                images_insights.append({
                    "media_url": url,
                    "image_reason": reason
                })

            result = {
                "post_id": post_id,
                "caption": caption,
                "additional_context": additional_context,
                "timestamp": post.get("timestamp"),
                "likes": post.get("likes"),
                "comments": post.get("comments"),
                "views": post.get("views"),
                "images_insights": images_insights,
                "post_type": "top" if is_top else "bottom"
            }
            results.append(result)
            print(f"Completed analysis for post ID: {post_id}")
        return results

    enriched_posts.extend(process_posts(top_posts, is_top=True))
    enriched_posts.extend(process_posts(bottom_posts, is_top=False))

    try:
        print(f"\nSaving results to {output_json_path} ...")
        with open(output_json_path, "w") as f:
            json.dump(enriched_posts, f, indent=4)
        print(f"✅ OpenAI image + caption + context reason analysis saved successfully to '{output_json_path}'")
    except Exception as e:
        print(f"Failed to save results: {e}")
