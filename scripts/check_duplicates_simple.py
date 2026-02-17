"""
Check for duplicate post_ids in local database
"""
import os
import sys
from collections import Counter

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import SessionLocal, ContentMapping

def check_duplicates():
    """Check local database for duplicate post_ids"""

    db = SessionLocal()
    try:
        all_mappings = db.query(ContentMapping).all()

        print("=" * 60)
        print(f"📊 Database Analysis")
        print("=" * 60)
        print(f"Total mappings in database: {len(all_mappings)}")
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
                    print(f"        reuse_count: {v.reuse_count}")
                print()

            print(f"Total duplicate post_ids: {len(duplicates)}")
            print(f"Total extra mappings: {sum(count - 1 for count in duplicates.values())}")
        else:
            print("✅ No duplicates found")

        print()
        print("=" * 60)
        print("Summary:")
        print("=" * 60)
        print(f"WordPress posts (your count): 179")
        print(f"Pinecone vectors (your count): 198")
        print(f"Local database mappings: {len(all_mappings)}")
        print(f"Difference: 198 - 179 = 19 extra vectors")

        if duplicates:
            extra_vectors = sum(count - 1 for count in duplicates.values())
            print(f"Duplicates account for: {extra_vectors} extra vectors")
            print(f"Unexplained: {19 - extra_vectors} vectors")

    finally:
        db.close()

if __name__ == "__main__":
    check_duplicates()
