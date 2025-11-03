"""
Backfill existing WordPress posts into Pinecone vector database
"""
import requests
import time
import sys

# Configuration
WORDPRESS_URL = "https://vetnearme.ai"
API_URL = "https://exemplary-delight-production-91f7.up.railway.app"

def get_all_posts():
    """Fetch all published posts from WordPress"""
    posts = []
    page = 1
    per_page = 100

    print(f"📥 Fetching posts from WordPress...")

    while True:
        url = f"{WORDPRESS_URL}/wp-json/wp/v2/posts"
        params = {
            'status': 'publish',
            'per_page': per_page,
            'page': page,
            '_fields': 'id,title,content,categories,date'
        }

        response = requests.get(url, params=params)

        if response.status_code != 200:
            print(f"❌ Error fetching posts: {response.status_code}")
            break

        batch = response.json()
        if not batch:
            break

        posts.extend(batch)
        print(f"   Fetched page {page}: {len(batch)} posts")

        # Check if there are more pages
        total_pages = int(response.headers.get('X-WP-TotalPages', 1))
        if page >= total_pages:
            break

        page += 1

    print(f"✅ Total posts fetched: {len(posts)}")
    return posts

def get_category_name(category_id):
    """Get category name from ID"""
    try:
        url = f"{WORDPRESS_URL}/wp-json/wp/v2/categories/{category_id}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json().get('name', 'Uncategorized')
    except:
        pass
    return 'Uncategorized'

def store_post_in_pinecone(post):
    """Store a single post in Pinecone via API"""
    # Extract content (WordPress returns HTML, we'll send it as-is)
    content = post.get('content', {}).get('rendered', '')
    title = post.get('title', {}).get('rendered', '')
    post_id = str(post.get('id'))

    # Get category
    categories = post.get('categories', [])
    category = get_category_name(categories[0]) if categories else 'Uncategorized'

    # Strip HTML tags for cleaner content
    import re
    content_text = re.sub('<[^<]+?>', '', content)
    content_text = content_text.strip()

    if not content_text:
        return False, "Empty content"

    # Prepare payload
    payload = {
        'post_id': post_id,
        'title': title,
        'content': content_text,
        'category': category,
        'climate_zones': [],  # Will be enriched later
        'cities_used': []  # Will be enriched later
    }

    try:
        response = requests.post(
            f"{API_URL}/content/store",
            json=payload,
            timeout=30
        )

        if response.status_code == 200:
            data = response.json()
            return True, data.get('vector_id')
        else:
            return False, f"HTTP {response.status_code}: {response.text[:100]}"
    except Exception as e:
        return False, str(e)

def backfill_all_posts():
    """Main backfill function"""
    print("\n" + "="*60)
    print("🚀 VetNearMe Content Backfill to Pinecone")
    print("="*60 + "\n")

    # Fetch all posts
    posts = get_all_posts()

    if not posts:
        print("❌ No posts found to backfill")
        return

    # Store each post
    print(f"\n📤 Storing {len(posts)} posts in Pinecone...\n")

    successful = 0
    failed = 0

    for i, post in enumerate(posts, 1):
        title = post.get('title', {}).get('rendered', 'Untitled')
        post_id = post.get('id')

        print(f"[{i}/{len(posts)}] Processing: {title[:50]}...")

        success, result = store_post_in_pinecone(post)

        if success:
            successful += 1
            print(f"   ✅ Stored with vector_id: {result}")
        else:
            failed += 1
            print(f"   ❌ Failed: {result}")

        # Rate limiting - be nice to the API
        time.sleep(0.5)

    # Summary
    print("\n" + "="*60)
    print("📊 Backfill Summary")
    print("="*60)
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"📈 Total: {len(posts)}")
    print(f"📊 Success Rate: {(successful/len(posts)*100):.1f}%")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        backfill_all_posts()
    except KeyboardInterrupt:
        print("\n\n⚠️  Backfill interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        sys.exit(1)
