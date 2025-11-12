import json

# Load the original JSON
with open("/Users/bhargavdesai/Desktop/MaxFluence AI/creator_data.json", "r") as f:
    data = json.load(f)

# Get all recent reels
reels = data.get("recent_reels", [])

# Filter for video reels only
video_reels = [r for r in reels if r.get("media_type") == "VIDEO"]

# Ensure view_count exists (default to 0 if missing)
for r in video_reels:
    r["views"] = r.get("views", 0)

# Sort by views (high to low for top, low to high for least)
sorted_by_views = sorted(video_reels, key=lambda r: r["views"], reverse=True)
top_3_videos = sorted_by_views[:3]
least_2_videos = sorted_by_views[-2:]

# Extract required fields function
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

# Build final data
output_data = {
    "top_3_reels": [extract_reel_data(r) for r in top_3_videos],
    "least_2_reels": [extract_reel_data(r) for r in least_2_videos]
}

# Save to new JSON file
output_path = "/Users/bhargavdesai/Desktop/MaxFluence AI/reels_analysis.json"
with open(output_path, "w") as out:
    json.dump(output_data, out, indent=4)

print(f"✅ Top 3 and least 2 reels saved to {output_path}")