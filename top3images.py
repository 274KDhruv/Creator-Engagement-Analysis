import json

# Load your images/posts JSON (ensure path is correct)
with open("creator_images.json", "r") as f:
    data = json.load(f)

# Extract post IDs and likes
posts_likes = [(item["post_id"], item.get("likes", 0)) for item in data]

# Sort to find top and bottom posts
posts_sorted_desc = sorted(posts_likes, key=lambda x: x[1], reverse=True)
posts_sorted_asc = sorted(posts_likes, key=lambda x: x[1])

# Select top 3 and bottom 2 posts by likes
top_3_post_ids = {post_id for post_id, _ in posts_sorted_desc[:3]}
bottom_2_post_ids = {post_id for post_id, _ in posts_sorted_asc[:2]}

# Filter the original data to include only selected posts
top_3_posts_data = [item for item in data if item["post_id"] in top_3_post_ids]
bottom_2_posts_data = [item for item in data if item["post_id"] in bottom_2_post_ids]

# Save the selected posts to a new JSON file with separate keys
output = {
    "top_3_posts": top_3_posts_data,
    "bottom_2_posts": bottom_2_posts_data
}

with open("top_bottom_posts.json", "w") as f:
    json.dump(output, f, indent=4)

print("✅ Top 3 and bottom 2 posts saved separately to 'top_bottom_posts.json'")
