"""
Clean up orphaned vectors in Pinecone (posts that no longer exist in WordPress)
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

WORDPRESS_URL = os.getenv('WORDPRESS_URL', 'https://vetnearme.ai')
API_URL = "https://exemplary-delight-production-91f7.up.railway.app"
API_KEY = os.getenv('VETNEARME_API_KEY', 'dev-key-12345')  # From .env

def get_all_wordpress_post_ids():
    """Fetch all published post IDs from WordPress"""
    post_ids = set()
    page = 1
    per_page = 100

    print("📥 Fetching all WordPress post IDs...")

    while True:
        url = f"{WORDPRESS_URL}/wp-json/wp/v2/posts"
        params = {
            'status': 'publish',
            'per_page': per_page,
            'page': page,
            '_fields': 'id'
        }

        response = requests.get(url, params=params)

        if response.status_code != 200:
            print(f"❌ Error fetching posts: {response.status_code}")
            break

        batch = response.json()
        if not batch:
            break

        for post in batch:
            post_ids.add(str(post['id']))

        print(f"   Page {page}: {len(batch)} posts")

        # Check if there are more pages
        total_pages = int(response.headers.get('X-WP-TotalPages', 1))
        if page >= total_pages:
            break

        page += 1

    print(f"✅ Found {len(post_ids)} published posts in WordPress\n")
    return post_ids


def get_all_pinecone_post_ids():
    """Fetch all post_ids from Pinecone via local database"""
    from database.models import SessionLocal, ContentMapping

    db = SessionLocal()
    try:
        mappings = db.query(ContentMapping).all()
        pinecone_posts = {str(m.local_id): m.vector_id for m in mappings}
        print(f"📊 Found {len(pinecone_posts)} posts tracked in local database\n")
        return pinecone_posts
    finally:
        db.close()


def cleanup_orphaned():
    """Remove vectors for posts that no longer exist in WordPress"""

    print("=" * 60)
    print("🧹 Pinecone Orphaned Vector Cleanup")
    print("=" * 60)
    print()

    # Get WordPress post IDs
    wp_post_ids = get_all_wordpress_post_ids()

    # Get Pinecone post IDs
    pinecone_posts = get_all_pinecone_post_ids()

    # Find orphaned posts (in Pinecone but not in WordPress)
    orphaned = {
        post_id: vector_id
        for post_id, vector_id in pinecone_posts.items()
        if post_id not in wp_post_ids
    }

    if not orphaned:
        print("✅ No orphaned vectors found! Everything is in sync.")
        return

    print(f"⚠️  Found {len(orphaned)} orphaned posts:")
    print()
    for post_id in sorted(orphaned.keys()):
        print(f"   - Post ID {post_id} (vector: {orphaned[post_id]})")
    print()

    # Ask for confirmation
    response = input(f"Delete these {len(orphaned)} orphaned vectors? (yes/no): ")

    if response.lower() != 'yes':
        print("❌ Cleanup cancelled")
        return

    print()
    print("🗑️  Deleting orphaned vectors...")
    print()

    deleted = 0
    failed = 0

    for post_id, vector_id in orphaned.items():
        try:
            # Call API delete endpoint with API key
            response = requests.delete(
                f"{API_URL}/content/{post_id}",
                params={'api_key': API_KEY},
                timeout=10
            )

            if response.status_code == 200:
                print(f"✅ Deleted post {post_id}")
                deleted += 1
            else:
                print(f"❌ Failed to delete post {post_id}: {response.status_code}")
                failed += 1

        except Exception as e:
            print(f"❌ Error deleting post {post_id}: {str(e)}")
            failed += 1

    print()
    print("=" * 60)
    print("Cleanup Summary:")
    print("=" * 60)
    print(f"✅ Deleted: {deleted}")
    print(f"❌ Failed: {failed}")
    print()

    if deleted > 0:
        print("💡 Your Pinecone index is now clean!")
        print(f"   Expected vectors: {len(wp_post_ids)}")
        print(f"   Should now have: ~{len(wp_post_ids)} (check Pinecone dashboard)")


if __name__ == "__main__":
    cleanup_orphaned()
