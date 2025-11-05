# Quick Start: Modify Scenario 02 (Koala Article Generator)

## Overview
Add 3 modules to check Pinecone BEFORE calling Koala.ai. Reuse existing articles when similarity ≥ 85%.

---

## Module Configurations

### Module 2A: HTTP - Search Pinecone
**Position:** After Module 1 (Watch Google Sheets), before Koala

**Configuration:**
- **Method:** POST
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/search`
- **Headers:**
  - `Content-Type`: `application/json`

**Body (JSON):**
```json
{
  "location": {
    "city": "{{1.B}}",
    "state": "{{1.C}}",
    "lat": 0,
    "lng": 0
  },
  "section": "{{1.I}}",
  "category": "{{1.H}}",
  "limit": 1
}
```

**Column Mapping:**
- `{{1.B}}` = City (Column B)
- `{{1.C}}` = State (Column C)
- `{{1.H}}` = Keyword (Column H) - e.g., "protecting small pets from insect stings"
- `{{1.I}}` = Category (Column I) - e.g., "Emergency Care"

**Output:**
```json
{
  "strategy": "reuse_existing",
  "results": [
    {
      "content_id": "21499f07cb0d2ee4",
      "post_id": 4567,
      "similarity": 0.974,
      "title": "Protecting Small Pets From Insect Stings...",
      "category": "Health & Wellness"
    }
  ]
}
```

---

### Module 2B: Router - Decide Reuse vs Generate

**Route 1: Reuse Existing (≥85%)**
- **Filter:** `{{2A.results[1].similarity}}` ≥ `0.85`
- **Next Module:** WordPress > Get (retrieve existing article)
  - **Post ID:** `{{2A.results[1].post_id}}`
- **Then:** Update Google Sheet with reuse data
- **Skip:** Koala generation

**Route 2: Localize Content (60-85%)**
- **Filter:** `{{2A.results[1].similarity}}` ≥ `0.60` AND < `0.85`
- **Next Module:** WordPress > Get (retrieve similar article)
  - **Post ID:** `{{2A.results[1].post_id}}`
- **Then:** Send to Koala with "localize for [City]" instruction
- **Cost Savings:** ~30% vs full generation

**Route 3: Generate New (<60%)**
- **Filter:** `{{2A.results[1].similarity}}` < `0.60`
- **Next Module:** Continue to Koala as normal
- **No changes to existing workflow**

---

### Module 2C: Google Sheets - Update Sheet (Reuse Path)

**Configuration:**
- **Action:** Update Row
- **Row:** `{{1.__ROW_NUMBER__}}`

**New Columns to Add:**
- **Column Y (Similarity Score):** `{{formatNumber(2A.results[1].similarity; 2; .; ,)}}%`
- **Column Z (Source Article):** `{{2A.results[1].title}}`
- **Column AA (Strategy):** `{{2A.strategy}}`
- **Column AB (Cost Impact):** `$0.05 saved`
- **Column AC (Source Post ID):** `{{2A.results[1].post_id}}`

---

## Decision Thresholds

| Similarity | Strategy | Action | Cost Savings |
|-----------|----------|--------|--------------|
| **≥85%** | `reuse_existing` | Copy existing article with minimal changes | **$0.05** (100%) |
| **60-85%** | `localize_content` | Adapt article for new city | **$0.015** (30%) |
| **<60%** | `generate_new` | Create new content with Koala | $0 (0%) |

---

## Testing Checklist

### Test Case 1: Exact Match (97.4% similarity)
- **Input:**
  - City: Orlando, FL
  - Keyword: "protecting small pets from insect stings"
  - Category: Emergency Care
- **Expected:**
  - Strategy: `reuse_existing`
  - Router: Route 1 (Reuse)
  - Cost: $0.05 saved

### Test Case 2: Moderate Match (71% similarity)
- **Input:**
  - City: Jacksonville, FL
  - Keyword: "pet care resources"
  - Category: Pet Care & Resources
- **Expected:**
  - Strategy: `localize_content`
  - Router: Route 2 (Localize)
  - Cost: $0.015 saved

### Test Case 3: No Match (<60% similarity)
- **Input:**
  - City: Boise, ID
  - Keyword: "exotic bird breeding regulations"
  - Category: General
- **Expected:**
  - Strategy: `generate_new`
  - Router: Route 3 (Generate)
  - Cost: $0 saved (normal Koala cost)

---

## API Response Fields

**Key Fields for Make.com:**

| Field | Description | Use Case |
|-------|-------------|----------|
| `post_id` | WordPress article ID | WordPress > Get module |
| `similarity` | Match score (0-1) | Router decisions |
| `strategy` | Recommended action | Display in sheets |
| `title` | Article title | Reference tracking |
| `content_id` | Pinecone vector ID | Internal use only |

---

## Common Issues

### Issue: "No results found"
**Solution:**
- Check that keyword (Column H) is populated
- Verify the 168 articles are in Pinecone (check Railway logs)
- Test API directly: `https://exemplary-delight-production-91f7.up.railway.app/health`

### Issue: "Similarity always low (<50%)"
**Solution:**
- Verify deployment is current (keyword-only queries + title-only embeddings)
- Check that keyword describes the article topic accurately

### Issue: "post_id is null"
**Solution:**
- Ensure backfill completed successfully
- Check Pinecone metadata includes post_id field

---

## ROI Calculator

**Assumptions:**
- 200 articles/month
- 30% reuse rate (similarity ≥85%)
- 25% localization rate (similarity 60-85%)
- Koala cost: $0.05 per article

**Monthly Savings:**
- Reuse: 60 articles × $0.05 = **$3.00**
- Localize: 50 articles × $0.015 = **$0.75**
- **Total Monthly Savings: $3.75**
- **Annual Savings: $45.00**

*Note: This is for Scenario 02 only. See main README.md for full system ROI.*

---

## Next Steps

1. ✅ Test API search with your keyword
2. ✅ Add Module 2A (HTTP Search)
3. ✅ Add Module 2B (Router)
4. ✅ Add Module 2C (Update Sheet)
5. ✅ Run test with 1-2 articles
6. ✅ Monitor similarity scores for 1 week
7. ✅ Adjust threshold if needed (85% → 80%?)

---

**Questions?** Test the API directly:
```bash
curl -X POST https://exemplary-delight-production-91f7.up.railway.app/content/search \
  -H "Content-Type: application/json" \
  -d '{
    "location": {"city": "Orlando", "state": "FL"},
    "section": "Emergency Care",
    "category": "protecting small pets from insect stings",
    "limit": 1
  }'
```
