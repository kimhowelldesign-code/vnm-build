"""
Test that post_id is included in search results
"""
import requests
import json

API_URL = "https://exemplary-delight-production-91f7.up.railway.app"

payload = {
    "location": {
        "city": "Orlando",
        "state": "FL",
        "lat": 28.5383,
        "lng": -81.3792
    },
    "section": "Emergency Care",
    "category": "protecting small pets from insect stings",
    "limit": 1
}

print("🔍 Testing for post_id field in search results...\n")

response = requests.post(
    f"{API_URL}/content/search",
    json=payload,
    timeout=30
)

if response.status_code == 200:
    data = response.json()

    print("=" * 60)
    print("RAW JSON RESPONSE:")
    print("=" * 60)
    print(json.dumps(data, indent=2))
    print("=" * 60)

    if data.get('results') and len(data['results']) > 0:
        result = data['results'][0]
        print("\n✅ Top Result Fields:")
        for key, value in result.items():
            print(f"  - {key}: {value}")

        if 'post_id' in result:
            print(f"\n✅ SUCCESS: post_id field is present!")
            print(f"   WordPress Post ID: {result['post_id']}")
        else:
            print(f"\n❌ ERROR: post_id field is MISSING from results!")
            print(f"   Available fields: {list(result.keys())}")
    else:
        print("\n⚠️  No results found")
else:
    print(f"❌ Error: HTTP {response.status_code}")
    print(response.text)
