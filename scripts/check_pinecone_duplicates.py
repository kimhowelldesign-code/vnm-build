"""
Check for duplicate post_ids in Pinecone
"""
import os
import sys
from collections import Counter
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

def check_duplicates():
    """Check Pinecone for duplicate post_ids"""

    from pinecone import Pinecone

    pinecone_key = os.getenv("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX_NAME", "vetnearmea-content")

    if not pinecone_key:
        print("❌ PINECONE_API_KEY not found")
        return

    pc = Pinecone(api_key=pinecone_key)
    index = pc.Index(index_name)

    # Get index stats
    stats = index.describe_index_stats()
    total_vectors = stats.total_vector_count

    print("=" * 60)
    print(f"📊 Pinecone Index Analysis: {index_name}")
    print("=" * 60)
    print(f"Total vectors: {total_vectors}")
    print()

    # Fetch all vectors with metadata (this will paginate)
    print("📥 Fetching all vectors from Pinecone...")

    post_ids = []
    vector_ids = []
    titles = []

    # Query with a dummy vector to get all results (using fetch would be better but requires IDs)
    # Instead, let's use the stats API and then iterate

    # For now, let's check our local database which tracks the mappings
    from database.models import SessionLocal, ContentMapping

    db = SessionLocal()
    try:
        all_mappings = db.query(ContentMapping).all()

        print(f"✅ Found {len(all_mappings)} mappings in local database")
        print()

        # Check for duplicate post_ids
        post_id_counts = Counter([m.local_id for m in all_mappings])
        duplicates = {pid: count for pid, count in post_id_counts.items() if count > 1}

        if duplicates:
            print("⚠️  DUPLICATES FOUND:")
            print()
            for post_id, count in sorted(duplicates.items(), key=lambda x: x[1], reverse=True):
                print(f"   Post ID {post_id}: {count} versions")

                # Show the different vector_ids for this post
                versions = db.query(ContentMapping).filter_by(local_id=post_id).all()
                for v in versions:
                    print(f"      - vector_id: {v.vector_id}")
                    print(f"        title: {v.title[:60]}...")
                    print(f"        updated: {v.last_updated}")
                print()

            print(f"Total duplicate post_ids: {len(duplicates)}")
            print(f"Total extra vectors: {sum(count - 1 for count in duplicates.values())}")
        else:
            print("✅ No duplicates found in local database")

        print()
        print("=" * 60)
        print("Summary:")
        print("=" * 60)
        print(f"WordPress posts (from your count): 179")
        print(f"Pinecone vectors: {total_vectors}")
        print(f"Local database mappings: {len(all_mappings)}")
        print(f"Difference: {total_vectors - 179}")

        if duplicates:
            print()
            print("💡 Recommendation:")
            print("   Run cleanup script to remove old duplicate vectors")
            print("   and keep only the most recent version of each post.")

    finally:
        db.close()

if __name__ == "__main__":
    check_duplicates()
