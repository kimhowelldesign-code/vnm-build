"""
Test keyword-based search like Make.com scenario
"""
import requests
import json

API_URL = "https://exemplary-delight-production-91f7.up.railway.app"

# Test search for the exact article we know exists:
# "Protecting Small Pets From Insect Stings"
# In Orlando, FL
payload = {
    "location": {
        "city": "Orlando",
        "state": "FL",
        "lat": 28.5383,
        "lng": -81.3792
    },
    "section": "Emergency Care",  # Column I
    "category": "protecting small pets from insect stings",  # Column H (keyword)
    "limit": 5
}

print("🔍 Testing keyword-based search (Make.com scenario)...\n")
print(f"Location: {payload['location']['city']}, {payload['location']['state']}")
print(f"Category (Column I): {payload['section']}")
print(f"Keyword (Column H): {payload['category']}\n")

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

            # Highlight if this is the exact article
            if "Protecting Small Pets From Insect Stings" in result.get('title', ''):
                print(f"   ⭐ THIS IS THE EXACT ARTICLE WE'RE SEARCHING FOR!")
    else:
        print("\n⚠️  No similar content found")

    print("\n" + "=" * 60)
else:
    print(f"❌ Error: HTTP {response.status_code}")
    print(response.text)
