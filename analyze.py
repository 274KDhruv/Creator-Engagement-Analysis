import os
import json
from dotenv import load_dotenv
from openai import AzureOpenAI

# Load environment variables
load_dotenv()

client = AzureOpenAI(
    api_version="2024-12-01-preview",
    azure_endpoint="https://vedan-mdkp7p2n-eastus2.cognitiveservices.azure.com/",
    api_key="",  # <-- Add your Azure key
)

def get_insight_suggestions(insight_text, analytics_text):
    system_prompt = """You are a conversational analytics assistant for Instagram creators.
- Share only analytics of the user's posts and reels (no generic advice, no code!).
- Organize the analysis using this helpful structure:
    1. Opening Summary
    2. Top Performance Highlights
    3. Visual Pattern Analysis
    4. Temporal Patterns
    5. Content Correlations
    6. Closing Observation
- After analytics, provide actionable, creative, growth-focused suggestions directly based on THE DATA.
    """
    user_message = f"INSIGHT IMAGE TEXT:\n{insight_text}\n\nPOST & REEL ANALYTICS:\n{analytics_text}"
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ],
        temperature=0.7,
        max_tokens=1000
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    # Extract text from image
    from Extract_test import extract_text_from_image
    image_path = "/Users/bhargavdesai/Downloads/instagram-audience-insights-800.jpeg"
    text_data = extract_text_from_image(image_path)  # OCR for insights summary

    # Load JSON analytics
    with open("/Users/bhargavdesai/Desktop/MaxFluence AI/top_bottom_posts_with_insights.json") as f:
        post_data = json.load(f)
    with open("/Users/bhargavdesai/Desktop/MaxFluence AI/reels_with_insights.json") as f:
        reel_data = json.load(f)

    # Format as readable analytics (you may further collapse to only essentials)
    analytics_text = f"Posts:\n{json.dumps(post_data, indent=2)}\n\nReels:\n{json.dumps(reel_data, indent=2)}"

    print("[GPT-4 ANALYTICS + SUGGESTIONS]")
    print(get_insight_suggestions(text_data, analytics_text))
