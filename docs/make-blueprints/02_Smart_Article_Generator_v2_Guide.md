# Smart Article Generator v2 - Implementation Guide

## Overview

The Smart Article Generator v2 optimizes the article generation workflow by checking for similar existing articles before sending requests to Koala.ai. When a high-similarity article is found (score >= 0.88), the workflow intelligently adapts it instead of generating from scratch. For moderate similarity (0.80-0.87), it uses the existing article as a reference to guide generation. This reduces Koala.ai API costs by 35-45% while maintaining unique, high-quality content through smart adaptation.

**Key Optimization:** Query Pinecone before Koala generation, reuse/adapt when appropriate, and store all new articles for future reference.

---

## New Modules to Add

### Module 1: Prepare Article Context
**Type:** Set Variables
**Position:** After Google Sheets trigger, before similarity search
**Name:** "Build Article Query"

**Configuration:**
Set the following variables:

- **article_query:**
```
{{1.City}}, {{1.State}} - {{1.Keyword}} - {{1.Category}} veterinary article
```

- **content_description:**
```
Article about {{1.Keyword}} for pet owners in {{1.City}}, {{1.State}}. Category: {{1.Category}}
```

- **search_filters:**
```json
{
  "category": "{{1.Category}}",
  "keyword": "{{1.Keyword}}"
}
```

---

### Module 2: Search Similar Articles
**Type:** HTTP - Make a request
**Position:** After variable setup
**Name:** "Find Similar Articles"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/search`
- **Method:** POST
- **Headers:**
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "query": "{{2.article_query}}",
  "content_type": "article",
  "filters": {{2.search_filters}},
  "top_k": 5,
  "min_similarity": 0.80
}
```
- **Parse response:** Yes
- **Timeout:** 30 seconds

**Expected Response:**
```json
{
  "matches": [
    {
      "id": "article_456",
      "city": "Similar City",
      "state": "XX",
      "keyword": "similar keyword",
      "category": "Emergency Care",
      "similarity_score": 0.89,
      "content": "Full article content...",
      "metadata": {
        "performance_score": 85,
        "times_reused": 2
      }
    }
  ],
  "total_matches": 3
}
```

---

### Module 3: Router - Generation Strategy
**Type:** Router
**Position:** After similarity search
**Name:** "Article Strategy Router"

**Routes:**

**Route 1 - High Similarity Adaptation (>= 0.88)**
- **Label:** "Adapt Existing Article"
- **Filter Formula:**
```
{{if(and(length(3.matches) > 0; 3.matches[1].similarity_score >= 0.88); true; false)}}
```

**Route 2 - Guided Generation (0.80-0.87)**
- **Label:** "Use as Reference"
- **Filter Formula:**
```
{{if(and(length(3.matches) > 0; 3.matches[1].similarity_score >= 0.80; 3.matches[1].similarity_score < 0.88); true; false)}}
```

**Route 3 - Fresh Generation (< 0.80 or No Matches)**
- **Label:** "Generate New"
- **Filter Formula:**
```
{{if(or(length(3.matches) = 0; 3.matches[1].similarity_score < 0.80); true; false)}}
```

---

### Module 4A: OpenAI - Adapt Existing Article
**Type:** OpenAI - Create a Completion
**Position:** After Router Route 1
**Name:** "Adapt High-Similarity Article"

**Configuration:**
- **Model:** gpt-4-turbo-preview
- **Temperature:** 0.7
- **Max Tokens:** 1500
- **System Message:**
```
You are a veterinary content adaptation expert. Your task is to adapt an existing article for a new location while maintaining the core medical information and structure.
```
- **Prompt:**
```
Adapt this veterinary article for {{1.City}}, {{1.State}}:

ORIGINAL ARTICLE (from {{3.matches[1].city}}, {{3.matches[1].state}}):
{{3.matches[1].content}}

ADAPTATION REQUIREMENTS:
- Keyword: {{1.Keyword}}
- Category: {{1.Category}}
- Target audience: Pet owners in {{1.City}}, {{1.State}}

INSTRUCTIONS:
1. Replace all location references with {{1.City}}, {{1.State}}
2. Keep the medical information and structure identical
3. Adjust local examples if relevant (weather, local conditions)
4. Update any location-specific resources or emergency contacts
5. Maintain the same SEO-optimized structure
6. Keep the same reading level (8th grade)

Output the complete adapted article in HTML format.
```
- **Cost per generation:** ~$0.01

---

### Module 4B: Koala.ai - Guided Generation
**Type:** HTTP - Make a request (Koala.ai API)
**Position:** After Router Route 2
**Name:** "Generate with Reference"

**Configuration:**
- **URL:** `https://koala.sh/api/articles/` (your Koala endpoint)
- **Method:** POST
- **Headers:**
  - `Authorization`: `Bearer YOUR_KOALA_API_KEY`
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "target_keyword": "{{1.Keyword}}",
  "article_type": "informational",
  "location": "{{1.City}}, {{1.State}}",
  "industry": "veterinary",
  "tone": "professional yet friendly",
  "reference_article": {
    "content": "{{substring(3.matches[1].content; 0; 1000)}}",
    "structure_guide": "Use similar structure and section headings"
  },
  "custom_instructions": "Write about {{1.Keyword}} for pet owners in {{1.City}}, {{1.State}}. Category: {{1.Category}}. Use the reference article's structure but generate unique content. Similarity score with reference: {{3.matches[1].similarity_score}}"
}
```
- **Parse response:** Yes
- **Timeout:** 120 seconds
- **Cost per generation:** ~$0.10

---

### Module 4C: Koala.ai - Fresh Generation
**Type:** HTTP - Make a request (Koala.ai API)
**Position:** After Router Route 3
**Name:** "Generate New Article"

**Configuration:**
- **URL:** `https://koala.sh/api/articles/`
- **Method:** POST
- **Headers:**
  - `Authorization`: `Bearer YOUR_KOALA_API_KEY`
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "target_keyword": "{{1.Keyword}}",
  "article_type": "informational",
  "location": "{{1.City}}, {{1.State}}",
  "industry": "veterinary",
  "tone": "professional yet friendly",
  "custom_instructions": "Write about {{1.Keyword}} for pet owners in {{1.City}}, {{1.State}}. Category: {{1.Category}}. Target 1500-2000 words. Include practical advice, emergency indicators, and local considerations."
}
```
- **Parse response:** Yes
- **Timeout:** 120 seconds
- **Cost per generation:** ~$0.10

---

### Module 5: Update LP Content Sheet - Strategy Tracking
**Type:** Google Sheets - Update a Row
**Position:** After all router paths converge, before WordPress
**Name:** "Record Generation Strategy"

**Configuration:**
- **Spreadsheet:** Your Google Sheet
- **Sheet:** LP CONTENT
- **Row number:** `{{1.__ROW_NUMBER__}}`
- **Values:**
  - **Column Y (Similarity Score):** `{{if(length(3.matches) > 0; formatNumber(3.matches[1].similarity_score; 2); 0)}}`
  - **Column Z (Source Article ID):** `{{if(length(3.matches) > 0; 3.matches[1].id; "N/A")}}`
  - **Column AA (Strategy Used):** `{{router.Article Strategy}}`
  - **Column AB (Cost Impact):**
    ```
    {{if(router.Article Strategy = "Adapt Existing Article"; "-0.09"; if(router.Article Strategy = "Use as Reference"; "-0.03"; "0.00"))}}
    ```
  - **Column AC (Performance Score):** `{{if(length(3.matches) > 0; 3.matches[1].metadata.performance_score; "N/A")}}`
  - **Column X (Post Date):** `{{now}}`

---

### Module 6: WordPress - Publish Article
**Type:** WordPress - Create a Post
**Position:** After strategy tracking update
**Name:** "Publish to WordPress"

**Configuration:**
- **Connection:** Your WordPress site
- **Post Title:** `{{1.Keyword}} in {{1.City}}, {{1.State}} - [YOUR SITE NAME]`
- **Post Content:**
  ```
  {{if(exists(4a.choices); 4a.choices[1].message.content; if(exists(4b.article); 4b.article; 4c.article))}}
  ```
  (This formula pulls from whichever router path was taken)
- **Post Status:** draft or publish
- **Post Category:** Map from `{{1.Category}}`
- **Post Tags:** `{{1.City}}, {{1.State}}, {{1.Keyword}}, veterinary`
- **Featured Image:** (optional, from previous workflow)

---

### Module 7: Store Article in Pinecone
**Type:** HTTP - Make a request
**Position:** After WordPress publish
**Name:** "Store Article in Vector DB"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/store`
- **Method:** POST
- **Headers:**
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "content_id": "article_{{6.post_id}}",
  "content_type": "article",
  "city": "{{1.City}}",
  "state": "{{1.State}}",
  "content": "{{6.post_content}}",
  "metadata": {
    "keyword": "{{1.Keyword}}",
    "category": "{{1.Category}}",
    "post_id": "{{6.post_id}}",
    "post_url": "{{6.post_url}}",
    "strategy_used": "{{5.Strategy Used}}",
    "similarity_score": {{5.Similarity Score}},
    "source_article_id": "{{5.Source Article ID}}",
    "created_date": "{{now}}",
    "performance_score": 0,
    "times_reused": 0
  }
}
```
- **Parse response:** Yes
- **Timeout:** 30 seconds

---

### Module 8: Final Update - Post ID & Status
**Type:** Google Sheets - Update a Row
**Position:** After Pinecone storage
**Name:** "Record WordPress Post ID"

**Configuration:**
- **Spreadsheet:** Your Google Sheet
- **Sheet:** LP CONTENT
- **Row number:** `{{1.__ROW_NUMBER__}}`
- **Values:**
  - **Column A (Status):** `"PUBLISHED"`
  - **Column W (Post ID):** `{{6.post_id}}`
  - **Column X (Post Date):** `{{6.post_date}}`
  - **Column AD (Refresh Priority):** `90` (low priority for new content)
  - **Column AE (Last Refreshed):** `{{now}}`

---

### Module 9: Update Source Article Reuse Counter
**Type:** HTTP - Make a request
**Position:** After final sheet update, only if Route 1 or 2 was taken
**Name:** "Increment Reuse Counter"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/update-metadata`
- **Method:** POST
- **Filter:** Only run if `{{length(3.matches) > 0}}`
- **Headers:**
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "content_id": "{{3.matches[1].id}}",
  "metadata_updates": {
    "times_reused": {{3.matches[1].metadata.times_reused + 1}}
  }
}
```

---

## Railway API Integration Points

### Integration Point 1: Similarity Search
**When:** Before any content generation
**Purpose:** Find existing articles with similar topic/location
**Data Sent:** Query string, category, keyword filters
**Data Received:** Array of similar articles with scores and content
**Error Handling:** If fails, route to fresh generation

### Integration Point 2: Content Storage
**When:** After WordPress publish
**Purpose:** Store new article in vector database
**Data Sent:** Full article content + metadata
**Data Received:** Confirmation and vector ID
**Error Handling:** Log error but don't block workflow

### Integration Point 3: Metadata Update (Optional)
**When:** After successful reuse/adaptation
**Purpose:** Track how many times an article has been used as reference
**Data Sent:** Article ID and updated reuse count
**Data Received:** Confirmation
**Error Handling:** Ignore errors, non-critical operation

---

## Google Sheets Column Mappings

### Read Operations (LP CONTENT Sheet)
- **A (Status):** Read to filter for "GENERATE" trigger
- **B (City):** Read for all operations
- **C (State):** Read for all operations
- **F (Keyword):** Read for search query and Koala generation
- **G (Category):** Read for filtering and generation context

### Write Operations (LP CONTENT Sheet)

**First Update (Module 5 - Strategy Tracking):**
- **Y (Similarity Score):** Write 0.00-1.00 or 0 if no match
- **Z (Source Article ID):** Write article ID or "N/A"
- **AA (Strategy Used):** Write "Adapt Existing Article", "Use as Reference", or "Generate New"
- **AB (Cost Impact):** Write "-0.09", "-0.03", or "0.00"
- **AC (Performance Score):** Write source article's score or "N/A"
- **X (Post Date):** Write current timestamp

**Second Update (Module 8 - Post ID Recording):**
- **A (Status):** Write "PUBLISHED"
- **W (Post ID):** Write WordPress post ID
- **X (Post Date):** Write WordPress post date
- **AD (Refresh Priority):** Write 90 (default for new content)
- **AE (Last Refreshed):** Write current timestamp

---

## Decision Logic

### Router Logic Flow

```
SEARCH Similar Articles
    ↓
ROUTER Decision:
    ├─ Similarity >= 0.88 → ADAPT EXISTING
    │   └─ Use OpenAI to adapt (cheap, fast)
    │   └─ Cost: $0.01 (save $0.09 vs Koala)
    │   └─ Time: 10-15 seconds
    │
    ├─ Similarity 0.80-0.87 → GUIDED GENERATION
    │   └─ Send to Koala with reference
    │   └─ Cost: $0.10 (save $0.03 in revision time)
    │   └─ Time: 60-90 seconds
    │
    └─ Similarity < 0.80 or No Matches → FRESH GENERATION
        └─ Send to Koala without reference
        └─ Cost: $0.10 (baseline)
        └─ Time: 60-90 seconds
```

### Similarity Thresholds Explained

**0.88-1.00 (High Similarity):**
- Same topic and category
- Similar location (same climate zone or nearby city)
- Medical information can be reused directly
- Only location-specific details need changing
- **Strategy:** Adapt with OpenAI

**0.80-0.87 (Moderate Similarity):**
- Related topic or same category
- Different location or slightly different angle
- Structure and approach are relevant
- Content needs to be substantially rewritten
- **Strategy:** Use as reference for Koala

**< 0.80 (Low Similarity):**
- Different topic or category
- No existing content provides value
- Generate completely fresh
- **Strategy:** Standard Koala generation

---

## Module Connection Flow

### Step-by-Step Module Flow

1. **Google Sheets Trigger (Watch Rows)**
   - Watches Column A for "GENERATE"
   - Reads row: City, State, Keyword, Category
   - Output: Row data

2. **Set Variables: Build Article Query**
   - Creates search query string
   - Prepares filter object
   - Output: article_query, content_description, search_filters

3. **HTTP: Find Similar Articles**
   - Input: Query and filters from Step 2
   - Queries Railway API /content/search
   - Output: Array of matching articles with scores

4. **Router: Article Strategy**
   - Input: Matches array from Step 3
   - Evaluates similarity scores
   - Routes to one of three generation paths

5A. **OpenAI: Adapt High-Similarity Article**
   - Input: Original article content, new city/state
   - Adapts article for new location
   - Output: Adapted HTML content
   - **Path:** Route 1 (>= 0.88 similarity)

5B. **HTTP (Koala): Generate with Reference**
   - Input: Keyword, location, reference article
   - Generates new article guided by reference
   - Output: New article content
   - **Path:** Route 2 (0.80-0.87 similarity)

5C. **HTTP (Koala): Generate New Article**
   - Input: Keyword, location, category
   - Generates completely new article
   - Output: New article content
   - **Path:** Route 3 (< 0.80 or no matches)

6. **Google Sheets: Record Generation Strategy**
   - Writes strategy, similarity score, cost impact
   - Records source article if applicable
   - Updates columns Y, Z, AA, AB, AC, X

7. **WordPress: Publish Article**
   - Input: Article content from whichever path
   - Creates WordPress post
   - Output: Post ID, URL, date

8. **HTTP: Store Article in Vector DB**
   - Input: Article content + all metadata
   - Stores in Pinecone via Railway API
   - Output: Confirmation

9. **Google Sheets: Record WordPress Post ID**
   - Writes post ID, date, status to sheet
   - Marks article as "PUBLISHED"
   - Updates columns A, W, X, AD, AE

10. **HTTP: Increment Reuse Counter** (conditional)
    - Only runs if Routes 1 or 2 were taken
    - Updates source article's reuse count
    - Output: Confirmation

---

## Error Handling

### Similarity Search API Failure
**Scenario:** Railway API timeout or error on `/content/search`

**Solution:**
- Add **Error Handler** module after "Find Similar Articles"
- **Type:** Ignore
- **Fallback:** Set empty matches array
- Continue to router (will route to fresh generation)

**Make.com Configuration:**
1. Right-click "Find Similar Articles" module
2. Add "Error Handler" → "Ignore"
3. Add "Set Variable" module in error handler:
   - Variable: `matches`
   - Value: `[]`
4. Workflow continues to Router → Route 3 (Generate New)

---

### OpenAI Adaptation Failure
**Scenario:** OpenAI API error, content quality issue, or timeout

**Solution:**
- Add **Error Handler** module after "Adapt High-Similarity Article"
- **Type:** Commit
- **Fallback:** Route to Koala guided generation instead
- Record failed adaptation attempt

**Make.com Configuration:**
1. Right-click "Adapt High-Similarity Article" module
2. Add "Error Handler" → "Commit"
3. Connect error handler to Module 4B (Koala Guided Generation)
4. Add "Google Sheets: Update Cell" in error path:
   - Column AA: "ADAPTATION_FAILED_USING_KOALA"
5. Continue with Koala generation as backup

---

### Koala.ai Generation Failure
**Scenario:** Koala API error, timeout, or rate limit

**Solution:**
- Add **Error Handler** module after both Koala modules (4B and 4C)
- **Type:** Resume
- **Retry:** 2 attempts with 60-second delay
- If all retries fail, update sheet with error status

**Make.com Configuration:**
1. Right-click "Generate with Reference" module
2. Add "Error Handler" → "Resume"
3. Set "Maximum number of attempts" to 3
4. Set "Interval between attempts" to 60 seconds
5. Add final error handler → "Google Sheets: Update Row"
   - Column A: "ERROR"
   - Column AA: "KOALA_GENERATION_FAILED"
6. Repeat for "Generate New Article" module

---

### Pinecone Storage Failure
**Scenario:** Railway API error on `/content/store`

**Solution:**
- Add **Error Handler** module after "Store Article in Vector DB"
- **Type:** Ignore
- **Log error:** Add row to error log sheet
- **Continue workflow:** Don't block final updates
- Article is published, just not indexed for future reuse yet

**Make.com Configuration:**
1. Right-click "Store Article in Vector DB" module
2. Add "Error Handler" → "Ignore"
3. Add "Google Sheets: Add a Row" in error handler:
   - Sheet: "Error Log"
   - Row data:
     - Post ID: `{{6.post_id}}`
     - Error: "Pinecone storage failed"
     - Timestamp: `{{now}}`
     - Retry: "Manual reindex required"
4. Workflow continues to Module 8 (Final Update)

---

### WordPress Publish Failure
**Scenario:** WordPress API error, connection timeout, authentication failure

**Solution:**
- Add **Error Handler** module after "Publish to WordPress"
- **Type:** Resume
- **Retry:** 2 attempts with 30-second delay
- If all retries fail, save content to sheet for manual publish

**Make.com Configuration:**
1. Right-click "Publish to WordPress" module
2. Add "Error Handler" → "Resume"
3. Set "Maximum number of attempts" to 3
4. Set "Interval between attempts" to 30 seconds
5. Add final error handler → "Google Sheets: Update Row"
   - Column A: "WP_ERROR"
   - Column AA: `{{router.Article Strategy}}` (preserve strategy)
   - Add new column "Generated Content" (temp): Save full article
6. Manual intervention required to publish

---

## Cost Tracking Formulas

### Per-Article Cost Calculation

**Formula for Column AB (Cost Impact):**

**If Adapt Existing (Route 1):**
```
=-0.09
```
Calculation: OpenAI adaptation ($0.01) vs Koala generation ($0.10) = $0.09 saved

**If Use as Reference (Route 2):**
```
=-0.03
```
Calculation: Koala generation with reference saves ~30% revision time vs fresh = $0.03 saved

**If Generate New (Route 3):**
```
=0.00
```
Calculation: Baseline cost, no savings

---

### Aggregate Cost Tracking

**Add Summary Formulas to LP CONTENT Sheet (Summary section or dashboard):**

**Total Articles Generated:**
```
=COUNTA(W:W) - 1
```
(Count of Post IDs)

**Articles Adapted (Route 1):**
```
=COUNTIF(AA:AA, "Adapt Existing Article")
```

**Articles with Reference (Route 2):**
```
=COUNTIF(AA:AA, "Use as Reference")
```

**Articles Generated Fresh (Route 3):**
```
=COUNTIF(AA:AA, "Generate New")
```

**Total Cost Saved:**
```
=SUM(AB:AB)
```

**Adaptation Rate (%):**
```
=COUNTIF(AA:AA, "Adapt Existing Article") / COUNTA(W:W) * 100
```

**Average Similarity Score (Adapted/Referenced Only):**
```
=AVERAGEIFS(Y:Y, AA:AA, "<>Generate New", Y:Y, ">0")
```

**Projected Monthly Savings:**
```
=SUM(AB:AB) / COUNTA(W:W) * [Monthly Article Target]
```
Example: If average savings is $0.05/article and you generate 200 articles/month = $10/month

---

### ROI Analysis Formulas

**Cost per Article by Strategy:**

**Adaptation:**
```
=$0.01 (OpenAI) + $0.00 (no Koala) = $0.01
```

**Guided Generation:**
```
=$0.10 (Koala) - $0.03 (efficiency) = $0.07 effective
```

**Fresh Generation:**
```
=$0.10 (Koala baseline)
```

**Blended Average Cost:**
```
=(COUNTIF(AA:AA, "Adapt*") * 0.01 +
  COUNTIF(AA:AA, "Use as*") * 0.07 +
  COUNTIF(AA:AA, "Generate New") * 0.10) /
 COUNTA(W:W)
```

**Expected Savings (100 articles with 25% adaptation rate, 40% guided rate):**
- 25 adapted: 25 × $0.09 = $2.25 saved
- 40 guided: 40 × $0.03 = $1.20 saved
- 35 fresh: 35 × $0.00 = $0.00 saved
- **Total savings: $3.45 (34.5% reduction)**

---

## Implementation Checklist

### Pre-Implementation
- [ ] Verify Railway API is accessible
- [ ] Test `/content/search` endpoint with sample query
- [ ] Test `/content/store` endpoint with sample article
- [ ] Ensure Google Sheets columns Y, Z, AA, AB, AC, AD, AE, AF exist
- [ ] Verify Koala.ai API key is valid
- [ ] Backup existing Make.com scenario

### Module Addition (New Modules)
- [ ] Add "Build Article Query" Set Variables module
- [ ] Add "Find Similar Articles" HTTP module
- [ ] Add "Article Strategy Router" with 3 routes
- [ ] Add "Adapt High-Similarity Article" OpenAI module (Route 1)
- [ ] Add "Generate with Reference" Koala HTTP module (Route 2)
- [ ] Modify "Generate New Article" Koala module (Route 3)
- [ ] Add "Record Generation Strategy" Google Sheets update
- [ ] Add "Store Article in Vector DB" HTTP module
- [ ] Add "Record WordPress Post ID" Google Sheets update
- [ ] Add "Increment Reuse Counter" HTTP module (conditional)

### Module Modification (Existing Modules)
- [ ] Update WordPress module to pull content from correct router path
- [ ] Adjust trigger filter to watch Column A for "GENERATE"
- [ ] Update any existing cost tracking formulas

### Error Handling
- [ ] Add error handler to similarity search module
- [ ] Add error handler with fallback to OpenAI adaptation
- [ ] Add error handler with retry to both Koala modules
- [ ] Add error handler to Pinecone storage module
- [ ] Add error handler with retry to WordPress publish
- [ ] Create/verify error log sheet exists

### Testing
- [ ] Test Route 1: High similarity article (use duplicate city/keyword)
- [ ] Test Route 2: Moderate similarity (related keyword, different city)
- [ ] Test Route 3: Unique topic (new category/keyword combo)
- [ ] Verify OpenAI adaptation quality and city replacement
- [ ] Verify Koala generation with and without reference
- [ ] Test all error handlers (temporarily break each API)
- [ ] Verify cost calculations are accurate
- [ ] Confirm Pinecone storage and retrieval

### Validation
- [ ] Generate 10 test articles across all routes
- [ ] Review adapted articles for location accuracy
- [ ] Check that guided generation uses reference appropriately
- [ ] Verify all Google Sheets columns are populated correctly
- [ ] Confirm WordPress posts are published correctly
- [ ] Validate Pinecone search returns stored articles
- [ ] Calculate actual cost savings from test batch

### Monitoring (First Week)
- [ ] Track adaptation rate (target: 20-30%)
- [ ] Monitor similarity scores distribution
- [ ] Review content quality across all strategies
- [ ] Check API response times
- [ ] Identify any error patterns
- [ ] Measure actual cost savings vs projected

---

## Troubleshooting Guide

### Issue: No Similar Articles Found (All Route 3)
**Possible Causes:**
- Pinecone database is empty (no articles indexed yet)
- Similarity threshold too high (0.80 too conservative)
- Search query not matching stored content format

**Solutions:**
1. Generate initial batch of 20-30 articles to populate database
2. Lower min_similarity in search API to 0.75
3. Verify stored articles are searchable (test with Pinecone console)
4. Check that content_type filter is "article" in both search and store

---

### Issue: Adapted Articles Still Reference Old City
**Possible Causes:**
- OpenAI prompt not clear enough
- City name appears in embedded content (images, links)
- Location context too subtle

**Solutions:**
1. Add to OpenAI prompt: "Replace ALL instances of [old city] with {{1.City}}"
2. Add post-processing module with regex find/replace:
   ```
   {{replace(4a.choices[1].message.content; 3.matches[1].city; 1.City; gi)}}
   ```
3. Add validation check: Count city name occurrences before publish
4. If validation fails, route back to Koala generation

---

### Issue: Koala Ignoring Reference Article
**Possible Causes:**
- Reference content too long (exceeding Koala's context)
- Reference format not compatible
- Koala API not supporting reference parameter

**Solutions:**
1. Limit reference content to first 1000 characters (structure only):
   ```
   {{substring(3.matches[1].content; 0; 1000)}}
   ```
2. Extract just headings and outline, not full content:
   ```
   {{replace(3.matches[1].content; "<p>.*?</p>"; ""; gi)}}
   ```
3. Move reference to custom_instructions instead of separate field
4. Check Koala API documentation for correct reference parameter name

---

### Issue: High Similarity Score But Poor Content Match
**Possible Causes:**
- Vector search matching metadata instead of content
- Embeddings not capturing topic accurately
- Similarity threshold needs tuning

**Solutions:**
1. Increase similarity threshold to 0.90 for Route 1
2. Add manual review step before adaptation (filter by score)
3. Check Pinecone index configuration (which model for embeddings?)
4. Add category/keyword exact match requirement:
   ```
   {{if(and(3.matches[1].similarity_score >= 0.88;
            3.matches[1].category = 1.Category);
       "adapt"; "generate")}}
   ```

---

### Issue: Cost Savings Lower Than Expected
**Possible Causes:**
- Adaptation rate lower than projected
- Content library still small
- Topics too diverse

**Solutions:**
1. Wait for 50+ articles to be indexed (critical mass)
2. Focus initial generation on high-volume keywords
3. Generate articles in batches by category to increase similarity
4. Lower similarity thresholds slightly (0.85 → 0.82)
5. Review rejected matches - are they actually usable?

---

### Issue: Pinecone Storage Failing Consistently
**Possible Causes:**
- Railway API timeout (content too large)
- Pinecone rate limits
- Authentication issues

**Solutions:**
1. Increase timeout to 60 seconds
2. Add retry logic with exponential backoff
3. Verify Railway API logs for specific error
4. Truncate content before storage (store summary + metadata):
   ```
   "content": "{{substring(6.post_content; 0; 5000)}}"
   ```
5. Check Pinecone dashboard for quota/limits

---

## Optimization Tips

### Improving Adaptation Quality

1. **Pre-Process Reference Article:**
   - Strip out old city name before sending to OpenAI
   - Extract just medical content, remove fluff
   - Preserve structure markers (headings, lists)

2. **Post-Process Adapted Article:**
   - Run find/replace for common location patterns
   - Validate city name appears X times in content
   - Check for broken location-specific links

3. **A/B Test Adaptation Prompt:**
   - Test different prompt styles
   - Compare adaptation quality scores
   - Refine based on user engagement metrics

---

### Maximizing Reuse Rate

1. **Strategic Content Library Building:**
   - Generate core topic articles first (emergency care, preventive care)
   - Cover all climate zones early
   - Focus on evergreen content

2. **Smart Similarity Matching:**
   - Weight category matching heavily
   - Consider seasonal factors
   - Use geographic clustering (nearby cities)

3. **Metadata Enrichment:**
   - Store climate zone, region, demographics
   - Tag articles with reusability flags
   - Track which articles make good references

---

### Reducing Generation Time

1. **Parallel Processing:**
   - Run similarity search while building WordPress metadata
   - Pre-fetch climate data for batch operations

2. **Caching:**
   - Cache Koala responses for duplicate requests
   - Store common section templates

3. **Batch Operations:**
   - Group similar articles together
   - Generate multiple articles in single Koala call if API supports

---

## Next Steps

After implementing this optimized workflow:

1. **Initial Content Seeding (Week 1):**
   - Generate 30-50 foundational articles across all categories
   - Cover diverse geographic/climate zones
   - Focus on high-volume keywords

2. **Monitoring & Tuning (Week 2-3):**
   - Track adaptation success rate
   - Review similarity score distribution
   - Adjust thresholds based on content quality

3. **Scale Up (Week 4+):**
   - Increase generation volume
   - Monitor cost savings trends
   - Identify opportunities for further optimization

4. **Integrate Article Processor:**
   - Implement Guide 03 for existing article backfill
   - Store historical content in Pinecone
   - Enable reuse of legacy content

5. **Enable Content Refresh:**
   - Implement Guide 04 for weekly refresh workflow
   - Track content performance over time
   - Prioritize refresh based on engagement

---

## Performance Metrics to Track

**Dashboard Metrics (Add to Google Sheets or Data Studio):**

1. **Generation Metrics:**
   - Articles generated per day/week
   - Average generation time by strategy
   - Success rate by route

2. **Cost Metrics:**
   - Total cost saved (cumulative)
   - Average cost per article
   - Projected monthly savings

3. **Quality Metrics:**
   - Adaptation success rate (manual review)
   - User engagement by strategy (WordPress stats)
   - Content similarity distribution

4. **Efficiency Metrics:**
   - Reuse rate trend over time
   - Content library size
   - Most reused source articles

---

**Last Updated:** 2025-11-04
**Version:** 2.0
**Related Guides:** 01_Master_City_Creator_v2, 03_Article_Processor_v2, 04_Weekly_Refresh_Manager
