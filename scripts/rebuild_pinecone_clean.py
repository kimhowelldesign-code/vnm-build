"""
Simple script to rebuild Pinecone with ONLY current WordPress posts
This is easier than trying to identify orphans
"""
import requests
import os
from dotenv import load_dotenv

load_dotenv()

WORDPRESS_URL = os.getenv('WORDPRESS_URL', 'https://vetnearme.ai')

print("=" * 60)
print("🔄 Rebuild Pinecone Index (Clean)")
print("=" * 60)
print()
print("This will:")
print("1. Clear ALL vectors from Pinecone")
print("2. Re-backfill with current 179 WordPress posts")
print("3. Result: Perfect 1:1 sync")
print()
print("⚠️  WARNING: This will delete ALL vectors in Pinecone!")
print()

# Get WordPress post count
response = requests.get(f"{WORDPRESS_URL}/wp-json/wp/v2/posts", params={'status': 'publish', 'per_page': 1})
total_posts = int(response.headers.get('X-WP-Total', 0))

print(f"WordPress has {total_posts} published posts")
print(f"Pinecone currently has ~198 vectors (19 extra)")
print()

response = input("Continue with clean rebuild? (yes/no): ")

if response.lower() != 'yes':
    print("❌ Cancelled")
    exit()

print()
print("=" * 60)
print("Step 1: Clear Pinecone")
print("=" * 60)
print()
print("⚠️  Go to your Pinecone dashboard:")
print("   1. Open https://app.pinecone.io/")
print("   2. Select 'vetnearmea-content' index")
print("   3. Click 'Delete All Vectors'")
print("   4. Confirm deletion")
print()

input("Press ENTER after you've cleared Pinecone...")

print()
print("=" * 60)
print("Step 2: Run Backfill")
print("=" * 60)
print()
print("Run this command:")
print()
print("  python3 scripts/backfill_content.py")
print()
print("This will:")
print(f"  - Fetch all {total_posts} posts from WordPress")
print(f"  - Store {total_posts} vectors in Pinecone")
print("  - Result: Perfect sync!")
print()
print("✅ After backfill, Pinecone will have exactly {total_posts} vectors")
print()
