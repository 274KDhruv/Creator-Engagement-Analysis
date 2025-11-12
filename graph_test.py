import requests
import json


# Inputs
ig_username = "tanmaybhat"
ig_user_id = "17841403212508797"
access_token = ""


required_fields = (
    "username,name,website,biography,followers_count,follows_count,media_count,profile_picture_url,"
    "media.limit(25){id,caption,media_type,media_url,thumbnail_url,permalink,timestamp,like_count,comments_count,view_count,children{media_url,media_type,thumbnail_url}}"
)


url = (
    f"https://graph.facebook.com/v17.0/{ig_user_id}"
    f"?fields=business_discovery.username({ig_username}){{{required_fields}}}"
    f"&access_token={access_token}"
)


response = requests.get(url)
data = response.json()
creator_data = data.get("business_discovery", {})


# Original formatted data
formatted = {
    "creator_info": {
        "username": creator_data.get("username"),
        "name": creator_data.get("name"),
        "biography": creator_data.get("biography"),
        "website": creator_data.get("website"),
        "followers": creator_data.get("followers_count"),
        "following": creator_data.get("follows_count"),
        "profile_picture": creator_data.get("profile_picture_url"),
    },
    "recent_reels": []
}


media_items = creator_data.get("media", {}).get("data", [])
image_list = []


for item in media_items:
    media_type = item.get("media_type")
    media_entry = {
        "id": item.get("id"),
        "caption": item.get("caption"),
        "media_type": media_type,
        "media_url": item.get("media_url"),
        "permalink": item.get("permalink"),
        "timestamp": item.get("timestamp"),
        "likes": item.get("like_count"),
        "comments": item.get("comments_count")
    }


    # Only add video-specific fields for video media
    if media_type == "VIDEO":
        media_entry["thumbnail_url"] = item.get("thumbnail_url")
        media_entry["views"] = item.get("view_count")


    formatted["recent_reels"].append(media_entry)


    # Store image and carousel data separately with likes, comments, views
    if media_type == "IMAGE":
        image_list.append({
            "post_id": item.get("id"),
            "media_url": item.get("media_url"),
            "caption": item.get("caption"),
            "timestamp": item.get("timestamp"),
            "likes": item.get("like_count"),
            "comments": item.get("comments_count"),
            "views": item.get("view_count", None)
        })
    elif media_type == "CAROUSEL_ALBUM":
        children = item.get("children", {}).get("data", [])
        carousel_images = []
        for child in children:
            if child.get("media_type") in ["IMAGE", "VIDEO"]:
                carousel_images.append({
                    "media_type": child.get("media_type"),
                    "media_url": child.get("media_url"),
                    "thumbnail_url": child.get("thumbnail_url"),
                    "likes": item.get("like_count"),
                    "comments": item.get("comments_count"),
                    "views": item.get("view_count", None)
                })
        image_list.append({
            "post_id": item.get("id"),
            "caption": item.get("caption"),
            "timestamp": item.get("timestamp"),
            "likes": item.get("like_count"),
            "comments": item.get("comments_count"),
            "views": item.get("view_count", None),
            "carousel": carousel_images
        })


# Save main formatted data
with open("creator_data.json", "w") as f:
    json.dump(formatted, f, indent=4)


# Save images/carousels only to a separate JSON with metrics
with open("creator_images.json", "w") as f:
    json.dump(image_list, f, indent=4)


print("✅ Data fetched and saved to 'creator_data.json' and 'creator_images.json'")
