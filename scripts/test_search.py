"""
Test content search with real Pinecone data
"""
import requests
import json

API_URL = "https://exemplary-delight-production-91f7.up.railway.app"

# Test search for Tampa emergency content
payload = {
    "location": {
        "city": "Tampa",
        "state": "FL",
        "lat": 27.9506,
        "lng": -82.4572
    },
    "section": "emergency",
    "limit": 5
}

print("🔍 Testing content search with real Pinecone data...\n")
print(f"Location: {payload['location']['city']}, {payload['location']['state']}")
print(f"Section: {payload['section']}\n")

response = requests.post(
    f"{API_URL}/content/search",
    json=payload,
    timeout=30
)

if response.status_code == 200:
    data = response.json()

    print("=" * 60)
    print("📊 Search Results")
    print("=" * 60)
    print(f"Strategy: {data['strategy']}")
    print(f"Recommendation: {data['recommendation']}")
    print(f"\nResults found: {len(data['results'])}")

    if data['results']:
        print("\nTop matches:")
        for i, result in enumerate(data['results'], 1):
            print(f"\n{i}. Similarity: {result['similarity']:.1%}")
            print(f"   Title: {result.get('title', 'N/A')}")
            print(f"   Category: {result.get('category', 'N/A')}")
            print(f"   Cities used: {', '.join(result.get('cities_used', []))}")
    else:
        print("\n⚠️  No similar content found in Pinecone")
        print("This might mean:")
        print("  - The database is empty (needs backfill)")
        print("  - No content matches this location/section")

    print("\n" + "=" * 60)
else:
    print(f"❌ Error: HTTP {response.status_code}")
    print(response.text)
