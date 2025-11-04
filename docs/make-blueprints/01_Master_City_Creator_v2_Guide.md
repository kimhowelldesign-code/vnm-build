# Master City Creator v2 - Implementation Guide

## Overview

The Master City Creator v2 optimizes the location creation workflow by checking for similar cities before generating new content. When a similar city is found (based on climate profile), the workflow intelligently reuses existing location page sections (Common ER Conditions, Seasonal Health Tips, Local Challenges) instead of regenerating them. This reduces AI generation costs by 40-60% per city while maintaining content quality through climate-appropriate information.

**Key Optimization:** Before creating any new city content, query Pinecone for similar locations and reuse applicable sections.

---

## New Modules to Add

### Module 1: Get Location Climate Profile
**Type:** HTTP - Make a request
**Position:** After initial Google Sheets trigger, before content generation
**Name:** "Get Climate Profile"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/location/profile`
- **Method:** POST
- **Headers:**
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "city": "{{1.City}}",
  "state": "{{1.State}}",
  "latitude": {{1.lat}},
  "longitude": {{1.lng}}
}
```
- **Parse response:** Yes
- **Timeout:** 30 seconds

**Expected Response:**
```json
{
  "climate_zone": "humid_subtropical",
  "average_temp": 65,
  "seasonal_patterns": ["hot_humid_summer", "mild_winter"],
  "profile_hash": "abc123..."
}
```

---

### Module 2: Search for Similar Cities
**Type:** HTTP - Make a request
**Position:** After getting climate profile
**Name:** "Search Similar Cities"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/search`
- **Method:** POST
- **Headers:**
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "query": "Location page for {{1.City}}, {{1.State}} with climate {{2.climate_zone}}",
  "content_type": "location_page",
  "filters": {
    "climate_zone": "{{2.climate_zone}}"
  },
  "top_k": 3,
  "min_similarity": 0.85
}
```
- **Parse response:** Yes
- **Timeout:** 30 seconds

**Expected Response:**
```json
{
  "matches": [
    {
      "id": "loc_123",
      "city": "Similar City",
      "state": "XX",
      "similarity_score": 0.92,
      "reusable_sections": {
        "common_er_conditions": "content here...",
        "seasonal_health_tips": "content here...",
        "local_challenges": "content here..."
      }
    }
  ],
  "total_matches": 1
}
```

---

### Module 3: Router - Strategy Decision
**Type:** Router
**Position:** After similarity search
**Name:** "Content Strategy Router"

**Routes:**

**Route 1 - Full Reuse (Similarity >= 0.90)**
- **Label:** "High Similarity - Reuse All"
- **Filter Formula:**
```
{{if(3.matches[].similarity_score >= 0.90; true; false)}}
```

**Route 2 - Partial Reuse (Similarity 0.85-0.89)**
- **Label:** "Moderate Similarity - Reuse Sections"
- **Filter Formula:**
```
{{if(and(3.matches[].similarity_score >= 0.85; 3.matches[].similarity_score < 0.90); true; false)}}
```

**Route 3 - Generate New (Similarity < 0.85 or No Matches)**
- **Label:** "Low/No Similarity - Generate Fresh"
- **Filter Formula:**
```
{{if(or(length(3.matches) = 0; 3.matches[].similarity_score < 0.85); true; false)}}
```

---

### Module 4A: Update Sheet - Full Reuse Path
**Type:** Google Sheets - Update a Row
**Position:** After Router Route 1
**Name:** "Update - Full Reuse Strategy"

**Configuration:**
- **Spreadsheet:** Your Google Sheet
- **Sheet:** LOCATIONS
- **Row number:** `{{1.__ROW_NUMBER__}}`
- **Values:**
  - **Column AH (Content Strategy):** `"FULL_REUSE"`
  - **Column AI (Source City):** `{{3.matches[1].city}}, {{3.matches[1].state}}`
  - **Column AJ (Similarity Score):** `{{formatNumber(3.matches[1].similarity_score; 2)}}`
  - **Column AL (Articles Reused):** `3`
  - **Column AM (Articles Generated):** `0`
  - **Column AN (Total Cost Saved):** `{{0.05 * 3}}` (3 sections × $0.05/section)

---

### Module 4B: Update Sheet - Partial Reuse Path
**Type:** Google Sheets - Update a Row
**Position:** After Router Route 2
**Name:** "Update - Partial Reuse Strategy"

**Configuration:**
- **Spreadsheet:** Your Google Sheet
- **Sheet:** LOCATIONS
- **Row number:** `{{1.__ROW_NUMBER__}}`
- **Values:**
  - **Column AH (Content Strategy):** `"PARTIAL_REUSE"`
  - **Column AI (Source City):** `{{3.matches[1].city}}, {{3.matches[1].state}}`
  - **Column AJ (Similarity Score):** `{{formatNumber(3.matches[1].similarity_score; 2)}}`
  - **Column AL (Articles Reused):** `2`
  - **Column AM (Articles Generated):** `1`
  - **Column AN (Total Cost Saved):** `{{0.05 * 2}}`

---

### Module 4C: Update Sheet - New Generation Path
**Type:** Google Sheets - Update a Row
**Position:** After Router Route 3
**Name:** "Update - New Generation Strategy"

**Configuration:**
- **Spreadsheet:** Your Google Sheet
- **Sheet:** LOCATIONS
- **Row number:** `{{1.__ROW_NUMBER__}}`
- **Values:**
  - **Column AH (Content Strategy):** `"GENERATE_NEW"`
  - **Column AI (Source City):** `"N/A"`
  - **Column AJ (Similarity Score):** `0`
  - **Column AL (Articles Reused):** `0`
  - **Column AM (Articles Generated):** `3`
  - **Column AN (Total Cost Saved):** `0`

---

### Module 5: Generate Location Content (Modified)
**Type:** OpenAI - Create a Completion
**Position:** After all router paths converge
**Name:** "Generate City Page Content"

**Configuration:**
- **Model:** gpt-4-turbo-preview
- **Temperature:** 0.7
- **Max Tokens:** 2000
- **Prompt:**
```
Create a location page for {{1.City}}, {{1.State}}.

Climate Zone: {{2.climate_zone}}
Content Strategy: {{router.Content Strategy}}

{{if(router.Content Strategy = "FULL_REUSE"; "REUSE these sections exactly:

Common ER Conditions:
" + 3.matches[1].reusable_sections.common_er_conditions + "

Seasonal Health Tips:
" + 3.matches[1].reusable_sections.seasonal_health_tips + "

Local Challenges:
" + 3.matches[1].reusable_sections.local_challenges; "")}}

{{if(router.Content Strategy = "PARTIAL_REUSE"; "REUSE these sections and adapt for " + 1.City + ":

Common ER Conditions (adapt):
" + 3.matches[1].reusable_sections.common_er_conditions + "

Seasonal Health Tips (adapt):
" + 3.matches[1].reusable_sections.seasonal_health_tips + "

Generate NEW Local Challenges section specific to " + 1.City; "")}}

{{if(router.Content Strategy = "GENERATE_NEW"; "Generate all sections fresh for " + 1.City + ", " + 1.State + " based on climate zone: " + 2.climate_zone; "")}}

Format as HTML with proper headings.
```

---

### Module 6: Store Location in Pinecone
**Type:** HTTP - Make a request
**Position:** After content generation and WordPress publish
**Name:** "Store Location in Vector DB"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/store`
- **Method:** POST
- **Headers:**
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "content_id": "loc_{{1.Location ID}}",
  "content_type": "location_page",
  "city": "{{1.City}}",
  "state": "{{1.State}}",
  "content": "{{5.choices[1].message.content}}",
  "metadata": {
    "climate_zone": "{{2.climate_zone}}",
    "location_id": "{{1.Location ID}}",
    "strategy_used": "{{router.Content Strategy}}",
    "source_city": "{{if(length(1.Source City) > 0; 1.Source City; 'N/A')}}",
    "similarity_score": {{1.Similarity Score}},
    "latitude": {{1.lat}},
    "longitude": {{1.lng}},
    "created_date": "{{now}}"
  }
}
```
- **Parse response:** Yes
- **Timeout:** 30 seconds

---

## Railway API Integration Points

### Integration Point 1: Climate Profile Lookup
**When:** Immediately after Google Sheets trigger reads new city
**Purpose:** Get climate classification for similarity matching
**Error Handling:** If fails, default to "GENERATE_NEW" strategy

### Integration Point 2: Similarity Search
**When:** After climate profile is retrieved
**Purpose:** Find existing cities with similar climate/characteristics
**Error Handling:** If fails or returns no matches, route to "GENERATE_NEW"

### Integration Point 3: Content Storage
**When:** After content is generated and published to WordPress
**Purpose:** Store new location in vector database for future reuse
**Error Handling:** Log error but don't block workflow completion

---

## Google Sheets Column Mappings

### Read Operations (LOCATIONS Sheet)
- **A (Trigger):** Read to initiate workflow
- **B (City):** Read for all API calls and content generation
- **C (State):** Read for all API calls and content generation
- **D (Location ID):** Read for unique identification
- **G (lat):** Read for climate profile API call
- **H (lng):** Read for climate profile API call

### Write Operations (LOCATIONS Sheet)
- **AH (Content Strategy):** Write "FULL_REUSE", "PARTIAL_REUSE", or "GENERATE_NEW"
- **AI (Source City):** Write similar city name or "N/A"
- **AJ (Similarity Score):** Write similarity score (0.00-1.00) or 0
- **AK (Articles Needed):** Write total sections needed (usually 3)
- **AL (Articles Reused):** Write count of reused sections (0-3)
- **AM (Articles Generated):** Write count of newly generated sections (0-3)
- **AN (Total Cost Saved):** Write calculated savings
- **AO (Last Refresh Date):** Write today's date
- **AP (Next Refresh Date):** Write today + 90 days

---

## Decision Logic

### Router Logic Flow

```
GET Climate Profile
    ↓
SEARCH Similar Cities
    ↓
ROUTER Decision:
    ├─ Similarity >= 0.90 → FULL_REUSE
    │   └─ Reuse all 3 sections
    │   └─ Cost Saved: $0.15
    │
    ├─ Similarity 0.85-0.89 → PARTIAL_REUSE
    │   └─ Reuse 2 sections, generate 1
    │   └─ Cost Saved: $0.10
    │
    └─ Similarity < 0.85 or No Matches → GENERATE_NEW
        └─ Generate all 3 sections
        └─ Cost Saved: $0.00
```

### Filter Formulas Reference

**High Similarity Filter:**
```
{{if(and(length(3.matches) > 0; 3.matches[1].similarity_score >= 0.90); true; false)}}
```

**Moderate Similarity Filter:**
```
{{if(and(length(3.matches) > 0; 3.matches[1].similarity_score >= 0.85; 3.matches[1].similarity_score < 0.90); true; false)}}
```

**Low/No Similarity Filter:**
```
{{if(or(length(3.matches) = 0; 3.matches[1].similarity_score < 0.85); true; false)}}
```

---

## Module Connection Flow

### Step-by-Step Module Flow

1. **Google Sheets Trigger (Watch Rows)**
   - Watches Column A for "CREATE"
   - Reads entire row data
   - Output: Row data including City, State, lat, lng, Location ID

2. **HTTP: Get Climate Profile**
   - Input: City, State, lat, lng from Step 1
   - Output: climate_zone, profile_hash, seasonal_patterns

3. **HTTP: Search Similar Cities**
   - Input: City, State, climate_zone from Steps 1 & 2
   - Output: Array of matches with similarity scores and reusable content

4. **Router: Content Strategy**
   - Input: Matches array from Step 3
   - Evaluates similarity scores
   - Routes to one of three paths

5A. **Google Sheets: Update Row (Full Reuse)**
   - Writes strategy, source city, scores to columns AH-AN
   - Path: High similarity route

5B. **Google Sheets: Update Row (Partial Reuse)**
   - Writes strategy, source city, scores to columns AH-AN
   - Path: Moderate similarity route

5C. **Google Sheets: Update Row (New Generation)**
   - Writes strategy info to columns AH-AN
   - Path: Low/no similarity route

6. **OpenAI: Generate Content**
   - Input: All data from previous steps
   - Dynamically adjusts prompt based on router path
   - Output: HTML content with reused/generated sections

7. **WordPress: Create Post**
   - Input: Content from Step 6
   - Creates location page in WordPress
   - Output: Post ID, URL

8. **HTTP: Store in Pinecone**
   - Input: All metadata + generated content
   - Stores for future similarity searches
   - Output: Confirmation

9. **Google Sheets: Final Update**
   - Records WordPress Post ID
   - Updates timestamp columns

---

## Error Handling

### Climate Profile API Failure
**Scenario:** Railway API timeout or error on `/location/profile`

**Solution:**
- Add **Error Handler** module after "Get Climate Profile"
- **Type:** Ignore
- **Fallback:** Set climate_zone to "unknown"
- Continue to similarity search (will return no matches)
- Route will go to "GENERATE_NEW" path

**Make.com Configuration:**
1. Right-click "Get Climate Profile" module
2. Add "Error Handler" → "Ignore"
3. Add "Set Variable" module in error handler
   - Variable: `climate_zone`
   - Value: `"unknown"`

---

### Similarity Search API Failure
**Scenario:** Railway API timeout or error on `/content/search`

**Solution:**
- Add **Error Handler** module after "Search Similar Cities"
- **Type:** Ignore
- **Fallback:** Set matches to empty array
- Router will automatically route to "GENERATE_NEW"

**Make.com Configuration:**
1. Right-click "Search Similar Cities" module
2. Add "Error Handler" → "Ignore"
3. Add "Set Variable" module in error handler
   - Variable: `matches`
   - Value: `[]`

---

### Content Storage API Failure
**Scenario:** Railway API timeout or error on `/content/store`

**Solution:**
- Add **Error Handler** module after "Store in Pinecone"
- **Type:** Ignore
- **Log error:** Add Google Sheets "Add a Row" to error log sheet
- **Continue workflow:** Don't block final updates

**Make.com Configuration:**
1. Right-click "Store Location in Vector DB" module
2. Add "Error Handler" → "Ignore"
3. Add "Google Sheets: Add a Row" in error handler
   - Sheet: "Error Log"
   - Row data: Location ID, Error message, Timestamp

---

### OpenAI Generation Failure
**Scenario:** OpenAI API error or content quality issues

**Solution:**
- Add **Error Handler** module after "Generate Content"
- **Type:** Resume
- **Retry:** 2 attempts with 30-second delay
- If still fails, update sheet with "GENERATION_FAILED" status

**Make.com Configuration:**
1. Right-click "Generate City Page Content" module
2. Add "Error Handler" → "Resume"
3. Set "Maximum number of attempts" to 3
4. Set "Interval between attempts" to 30 seconds
5. Add final error handler → "Google Sheets: Update Row"
   - Column AH: "GENERATION_FAILED"
   - Column A: "ERROR"

---

## Cost Tracking Formulas

### Per-Location Cost Calculation

**Formula for Column AN (Total Cost Saved):**
```
={{AL (Articles Reused)} * 0.05}
```

**Breakdown:**
- Each reused section saves approximately $0.05 in OpenAI API costs
- Full reuse (3 sections): $0.15 saved
- Partial reuse (2 sections): $0.10 saved
- New generation (0 sections): $0.00 saved

---

### Aggregate Cost Tracking

**Add Summary Formulas to LOCATIONS Sheet (Top row or separate summary area):**

**Total Locations Created:**
```
=COUNTA(D:D) - 1
```

**Total Sections Reused:**
```
=SUM(AL:AL)
```

**Total Sections Generated:**
```
=SUM(AM:AM)
```

**Total Cost Saved:**
```
=SUM(AN:AN)
```

**Reuse Rate (%):**
```
=SUM(AL:AL) / (SUM(AL:AL) + SUM(AM:AM)) * 100
```

**Average Similarity Score (for reused content):**
```
=AVERAGEIF(AH:AH, "FULL_REUSE", AJ:AJ) or =AVERAGEIF(AH:AH, "PARTIAL_REUSE", AJ:AJ)
```

---

### Expected Cost Savings

**Assumptions:**
- Average OpenAI cost per section: $0.05
- 3 sections per location page
- Target reuse rate: 50-60%

**Projected Savings (100 locations):**
- Without optimization: 300 sections × $0.05 = $15.00
- With optimization (55% reuse): 165 sections × $0.05 = $8.25 saved
- **Net savings: $8.25 (55% reduction)**

---

## Implementation Checklist

### Pre-Implementation
- [ ] Verify Railway API is running and accessible
- [ ] Test API endpoints with Postman/curl
- [ ] Ensure Google Sheets columns AH-AP exist
- [ ] Backup existing Make.com scenario

### Module Addition
- [ ] Add "Get Climate Profile" HTTP module
- [ ] Add "Search Similar Cities" HTTP module
- [ ] Add "Content Strategy Router" with 3 routes
- [ ] Add 3 Google Sheets update modules (one per route)
- [ ] Modify OpenAI prompt to handle reuse strategies
- [ ] Add "Store in Pinecone" HTTP module

### Error Handling
- [ ] Add error handler to climate profile module
- [ ] Add error handler to similarity search module
- [ ] Add error handler to content storage module
- [ ] Add error handler to OpenAI generation module
- [ ] Create error log sheet in Google Sheets

### Testing
- [ ] Test with high-similarity city pair (e.g., Miami & Fort Lauderdale)
- [ ] Test with moderate-similarity cities (same state, different climates)
- [ ] Test with unique city (should generate new)
- [ ] Test error handling (temporarily disable Railway API)
- [ ] Verify cost calculations are accurate

### Monitoring
- [ ] Track reuse rate in Google Sheets
- [ ] Monitor API response times
- [ ] Review similarity scores for accuracy
- [ ] Check content quality of reused sections
- [ ] Calculate actual cost savings after 1 week

---

## Troubleshooting Guide

### Issue: All Cities Route to "GENERATE_NEW"
**Possible Causes:**
- Railway API not returning matches
- Similarity threshold too high
- Climate profile not matching correctly

**Solutions:**
1. Lower min_similarity in search API call to 0.80
2. Check climate_zone values are consistent
3. Verify Pinecone has indexed location content

---

### Issue: Reused Content Not City-Specific
**Possible Causes:**
- OpenAI not properly adapting reused content
- Prompt instructions unclear

**Solutions:**
1. Update OpenAI prompt to include: "Replace all city names with {{1.City}}"
2. Add post-processing module to find/replace city names
3. Lower similarity threshold to require more adaptation

---

### Issue: Cost Savings Lower Than Expected
**Possible Causes:**
- Not enough cities in database yet
- Similarity thresholds too conservative
- Geographic spread too wide

**Solutions:**
1. Wait for 20-30 cities to be indexed before expecting high reuse
2. Adjust thresholds: 0.85 → 0.80 for partial reuse
3. Focus initial cities in same climate zones (Southeast, Southwest, etc.)

---

## Next Steps

After implementing this optimized workflow:

1. **Run Initial Batch:** Process 20-30 cities across different climate zones
2. **Analyze Results:** Review similarity scores and reuse rates
3. **Tune Thresholds:** Adjust similarity thresholds based on content quality
4. **Implement Article Optimizer:** Move to Guide 02 for article-level optimization
5. **Set Up Refresh Manager:** Move to Guide 04 for content refresh automation

---

**Last Updated:** 2025-11-04
**Version:** 2.0
**Related Guides:** 02_Smart_Article_Generator_v2, 05_City_Section_Optimizer
