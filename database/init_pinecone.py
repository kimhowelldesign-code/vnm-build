"""
Pinecone Vector Database Initialization Script
Initializes the vector database for VetNearMe content optimization
"""
import os
import sys
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def initialize_pinecone():
    """Initialize Pinecone vector database with proper indexes"""

    # Get API key from environment
    api_key = os.getenv("PINECONE_API_KEY")
    if not api_key:
        print("❌ Error: PINECONE_API_KEY not found in environment variables")
        print("Please set PINECONE_API_KEY in your .env file")
        sys.exit(1)

    print("🚀 Initializing Pinecone...")

    # Initialize Pinecone client
    pc = Pinecone(api_key=api_key)

    # Define index configuration
    index_name = "vetnearme-content"
    dimension = 384  # Dimension for all-MiniLM-L6-v2 model
    metric = "cosine"

    print(f"📊 Checking for existing index: {index_name}")

    # Check if index exists
    existing_indexes = pc.list_indexes()
    index_names = [idx.name for idx in existing_indexes]

    if index_name in index_names:
        print(f"✅ Index '{index_name}' already exists")
        index = pc.Index(index_name)
    else:
        print(f"📝 Creating new index: {index_name}")
        print(f"   - Dimension: {dimension}")
        print(f"   - Metric: {metric}")

        # Create serverless index
        pc.create_index(
            name=index_name,
            dimension=dimension,
            metric=metric,
            spec=ServerlessSpec(
                cloud='aws',
                region='us-east-1'
            )
        )

        print(f"✅ Created index: {index_name}")
        index = pc.Index(index_name)

    # Get index stats
    stats = index.describe_index_stats()
    print("\n📈 Index Statistics:")
    print(f"   - Total vectors: {stats.get('total_vector_count', 0)}")
    print(f"   - Dimension: {stats.get('dimension', dimension)}")
    print(f"   - Index fullness: {stats.get('index_fullness', 0)}")

    # Get namespaces if any
    namespaces = stats.get('namespaces', {})
    if namespaces:
        print(f"   - Namespaces: {list(namespaces.keys())}")

    print("\n✅ Pinecone initialization complete!")
    print(f"🔗 Index name: {index_name}")

    return index

def test_connection():
    """Test the Pinecone connection"""
    try:
        api_key = os.getenv("PINECONE_API_KEY")
        if not api_key:
            return False

        pc = Pinecone(api_key=api_key)
        indexes = pc.list_indexes()
        print(f"✅ Connection successful! Found {len(indexes)} indexes.")
        return True
    except Exception as e:
        print(f"❌ Connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("VetNearMe Content Optimization - Pinecone Setup")
    print("=" * 60)
    print()

    # Test connection first
    print("🔍 Testing connection...")
    if not test_connection():
        sys.exit(1)

    print()

    # Initialize the index
    try:
        index = initialize_pinecone()
        print("\n" + "=" * 60)
        print("Setup complete! You can now use the vector database.")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Error during initialization: {str(e)}")
        sys.exit(1)
