import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime

METRICOOL_URL = "https://metricool.com/hashtags-on-instagram/"
OUTPUT_JSON_FILE = "metricool_hashtags.json"

UNWANTED_KEYWORDS = [
    "metricool", "how to", "do instagram", "tracker", "tool", "2025", "should you"
]

def is_valid_category(name):
    """Check if category name is valid and doesn't contain unwanted keywords."""
    lowered = name.lower()
    return all(keyword not in lowered for keyword in UNWANTED_KEYWORDS)

def clean_category_name(text):
    """Clean category name by removing common prefixes/suffixes."""
    # Remove common patterns
    text = text.replace("Instagram Hashtags for", "").strip()
    text = text.replace("Hashtags for", "").strip()
    text = text.replace("hashtags", "").strip()
    text = text.replace("Hashtags", "").strip()
    text = text.strip(":#–— ")
    return text

def extract_hashtags_from_text(text):
    """Extract hashtags from text content."""
    words = text.split()
    hashtags = []
    for word in words:
        # Clean up the word and check if it starts with #
        cleaned_word = word.strip('.,!?;:"()[]{}')
        if cleaned_word.startswith('#') and len(cleaned_word) > 1:
            hashtags.append(cleaned_word)
    return hashtags

def scrape_metricool_instagram_hashtags():
    print("📡 Fetching page from Metricool...")
    try:
        response = requests.get(METRICOOL_URL)
        response.raise_for_status()
        print("✅ Page fetched successfully.")
    except requests.RequestException as e:
        print(f"❌ Error fetching page: {e}")
        return []

    print("🔍 Parsing HTML content...")
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Look for the main content area
    content = soup.find("div", class_="post-content") or soup.find("main") or soup
    
    categories = []
    current_category = None
    
    print("🧠 Extracting categories and hashtags...")
    
    # Process all elements that might contain categories or hashtags
    for element in content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'div', 'ul', 'ol']):
        text = element.get_text(strip=True)
        
        if not text:
            continue
            
        # Check if this is a category heading
        if element.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            # Look for patterns that indicate this is a category
            if any(keyword in text.lower() for keyword in ['hashtags', 'instagram', 'popular']):
                cleaned_category = clean_category_name(text)
                
                if cleaned_category and is_valid_category(cleaned_category):
                    current_category = cleaned_category
                    print(f"📁 Found category: {current_category}")
                    categories.append({
                        "category": current_category,
                        "hashtags": []
                    })
                else:
                    current_category = None
                    
        # Extract hashtags from current element if we have a valid category
        elif current_category and "#" in text:
            hashtags = extract_hashtags_from_text(text)
            if hashtags:
                print(f"➕ Adding {len(hashtags)} hashtags to '{current_category}'")
                categories[-1]["hashtags"].extend(hashtags)
    
    # If the above approach doesn't work well, try a more targeted approach
    if not categories:
        print("🔄 Trying alternative parsing method...")
        
        # Look for specific patterns or structures
        hashtag_sections = content.find_all('div', class_=['hashtag-list', 'tag-list']) or \
                          content.find_all('ul') or \
                          content.find_all('p')
        
        for section in hashtag_sections:
            section_text = section.get_text(strip=True)
            if "#" in section_text:
                hashtags = extract_hashtags_from_text(section_text)
                if hashtags:
                    # Try to find a preceding heading
                    prev_heading = None
                    for prev in section.find_all_previous(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
                        if prev.get_text(strip=True):
                            prev_heading = prev.get_text(strip=True)
                            break
                    
                    category_name = clean_category_name(prev_heading) if prev_heading else "General"
                    
                    if is_valid_category(category_name):
                        # Check if this category already exists
                        existing_cat = next((cat for cat in categories if cat["category"] == category_name), None)
                        if existing_cat:
                            existing_cat["hashtags"].extend(hashtags)
                        else:
                            categories.append({
                                "category": category_name,
                                "hashtags": hashtags
                            })
                            print(f"📁 Found category: {category_name}")
    
    print("🧹 Deduplicating hashtags within categories...")
    for entry in categories:
        seen = set()
        deduped = []
        for tag in entry["hashtags"]:
            tag_lower = tag.lower()
            if tag_lower not in seen:
                seen.add(tag_lower)
                deduped.append(tag)
        entry["hashtags"] = deduped
        print(f"✅ Final count for '{entry['category']}': {len(entry['hashtags'])} hashtags")
    
    # Filter out categories with no hashtags
    categories = [cat for cat in categories if cat["hashtags"]]
    
    # Sort categories for consistent output
    categories.sort(key=lambda x: x["category"])
    
    print("📝 Saving output to JSON...")
    output_data = {
        "scraped_on": datetime.now().isoformat(),
        "source": METRICOOL_URL,
        "data": categories
    }
    
    try:
        with open(OUTPUT_JSON_FILE, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        print(f"✅ Data saved to {OUTPUT_JSON_FILE}")
    except IOError as e:
        print(f"❌ Error saving file: {e}")
    
    return categories

def print_summary(categories):
    """Print a summary of scraped data."""
    print("\n📦 Scraped summary:")
    total_hashtags = sum(len(cat['hashtags']) for cat in categories)
    print(f"📊 Total categories: {len(categories)}")
    print(f"🏷️  Total hashtags: {total_hashtags}")
    
    for cat in categories:
        print(f"\n📚 Category: {cat['category']} ({len(cat['hashtags'])} hashtags)")
        # Show first 10 hashtags as preview
        preview = cat['hashtags'][:10]
        if len(cat['hashtags']) > 10:
            print(f"   {', '.join(preview)}... (+{len(cat['hashtags']) - 10} more)")
        else:
            print(f"   {', '.join(preview)}")

# Example usage for testing
if __name__ == "__main__":
    print("🚀 Starting Metricool hashtag scraper...\n")
    result = scrape_metricool_instagram_hashtags()
    
    if result:
        print_summary(result)
    else:
        print("❌ No data was scraped. Check the website structure or connection.")