# Weekly Refresh Manager - Implementation Guide

## Overview

The Weekly Refresh Manager is a NEW workflow that automatically identifies and updates outdated content based on performance metrics, age, and refresh priority scores. It queries the Railway API's refresh queue endpoint to get a prioritized list of articles needing updates, fetches the current content from WordPress, uses AI to refresh and improve it, and republishes with tracking. This keeps your content fresh, improves SEO rankings, and maintains user engagement without manual content audits.

**Key Benefit:** Automated content maintenance that prioritizes high-impact refreshes based on data, not guesswork.

---

## New Modules to Add

### Module 1: Schedule Trigger
**Type:** Schedule
**Position:** Workflow start
**Name:** "Weekly Refresh Trigger"

**Configuration:**
- **Schedule Type:** Week days
- **Days:** Monday (or your preferred day)
- **Time:** 6:00 AM (low-traffic time)
- **Timezone:** Your timezone
- **Additional Settings:**
  - Run once per week
  - Maximum execution time: 30 minutes

**Purpose:** Automatically runs every Monday morning to check for content needing refresh

---

### Module 2: Get Refresh Queue
**Type:** HTTP - Make a request
**Position:** After trigger
**Name:** "Fetch Priority Refresh List"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/refresh-queue`
- **Method:** GET
- **Headers:**
  - `Content-Type`: `application/json`
- **Query Parameters:**
  - `limit`: `10` (process top 10 articles per week)
  - `min_priority`: `70` (only high-priority refreshes)
  - `content_type`: `article` (or `location_page` for location refreshes)
- **Parse response:** Yes
- **Timeout:** 30 seconds

**Expected Response:**
```json
{
  "refresh_queue": [
    {
      "content_id": "article_789",
      "post_id": "789",
      "city": "Austin",
      "state": "TX",
      "keyword": "Emergency Vet Care",
      "category": "Emergency Care",
      "refresh_priority": 95,
      "reason": "High traffic, outdated (180 days old)",
      "last_refreshed": "2024-08-01",
      "days_since_refresh": 180,
      "performance_score": 85,
      "current_content_preview": "Your pet's emergency..."
    }
  ],
  "total_items": 15,
  "returned_items": 10
}
```

---

### Module 3: Iterator
**Type:** Iterator
**Position:** After refresh queue fetch
**Name:** "Process Each Article"

**Configuration:**
- **Array:** `{{1.refresh_queue}}`

**Purpose:** Loops through each article in the refresh queue one at a time

---

### Module 4: Get Current Article from WordPress
**Type:** WordPress - Get a Post
**Position:** Inside iterator loop
**Name:** "Fetch Current Article Content"

**Configuration:**
- **Connection:** Your WordPress site
- **Post ID:** `{{2.post_id}}`
- **Include:**
  - Content
  - Title
  - Excerpt
  - Categories
  - Tags
  - Custom fields
  - Metadata

**Output:** Full current article content and metadata

---

### Module 5: Search for Updated Information
**Type:** HTTP - Web Search (optional but recommended)
**Position:** After WordPress fetch
**Name:** "Find Latest Information"

**Configuration:**
- **URL:** Your preferred search API (Serper, Brave, Perplexity)
- **Query:**
```
{{2.keyword}} {{2.city}} {{2.state}} veterinary latest 2025
```
- **Limit:** 5 results
- **Date filter:** Past 6 months

**Purpose:** Find recent information to incorporate in refresh (current guidelines, new treatments, etc.)

**Alternative:** Skip this and rely on AI's training data cutoff

---

### Module 6: Router - Refresh Strategy
**Type:** Router
**Position:** After current content fetch
**Name:** "Refresh Strategy Router"

**Routes:**

**Route 1 - Critical Refresh (Priority >= 90)**
- **Label:** "Major Overhaul"
- **Filter Formula:**
```
{{if(2.refresh_priority >= 90; true; false)}}
```
- **Action:** Complete rewrite with AI

**Route 2 - Standard Refresh (Priority 80-89)**
- **Label:** "Update & Enhance"
- **Filter Formula:**
```
{{if(and(2.refresh_priority >= 80; 2.refresh_priority < 90); true; false)}}
```
- **Action:** Targeted updates to key sections

**Route 3 - Light Refresh (Priority 70-79)**
- **Label:** "Minor Updates"
- **Filter Formula:**
```
{{if(and(2.refresh_priority >= 70; 2.refresh_priority < 80); true; false)}}
```
- **Action:** Update dates, stats, add new paragraph

---

### Module 7A: OpenAI - Major Overhaul
**Type:** OpenAI - Create a Completion
**Position:** After Router Route 1
**Name:** "Complete Article Rewrite"

**Configuration:**
- **Model:** gpt-4-turbo-preview
- **Temperature:** 0.7
- **Max Tokens:** 2500
- **System Message:**
```
You are an expert veterinary content refresher. Your task is to completely rewrite an article while maintaining its core message, improving clarity, updating information, and enhancing SEO.
```
- **Prompt:**
```
TASK: Complete rewrite of this veterinary article

CURRENT ARTICLE:
Title: {{3.post_title}}
Content: {{3.post_content}}

ARTICLE DETAILS:
- Location: {{2.city}}, {{2.state}}
- Keyword: {{2.keyword}}
- Category: {{2.category}}
- Last refreshed: {{2.last_refreshed}} ({{2.days_since_refresh}} days ago)
- Performance score: {{2.performance_score}}
- Refresh reason: {{2.reason}}

REQUIREMENTS:
1. Maintain the core topic and keyword focus
2. Update any outdated information or statistics
3. Improve readability and engagement
4. Add fresh examples and scenarios
5. Enhance SEO optimization
6. Update for 2025 relevance
7. Keep location-specific ({{2.city}}, {{2.state}})
8. Match or exceed current word count ({{length(split(stripHTML(3.post_content); " "))}})
9. Improve structure with clear H2/H3 headings
10. Add actionable advice and clear calls-to-action

{{if(exists(4.results); "LATEST INFORMATION TO INCORPORATE:
" + join(map(4.results; "title" + ": " + "snippet"); "\n\n"); "")}}

OUTPUT FORMAT: HTML with proper semantic structure
```

---

### Module 7B: OpenAI - Standard Update
**Type:** OpenAI - Create a Completion
**Position:** After Router Route 2
**Name:** "Update Key Sections"

**Configuration:**
- **Model:** gpt-4-turbo-preview
- **Temperature:** 0.7
- **Max Tokens:** 1500
- **Prompt:**
```
TASK: Update and enhance this veterinary article

CURRENT ARTICLE:
Title: {{3.post_title}}
Content: {{3.post_content}}

ARTICLE DETAILS:
- Location: {{2.city}}, {{2.state}}
- Keyword: {{2.keyword}}
- Refresh reason: {{2.reason}}

REQUIREMENTS:
1. Keep the overall structure and flow
2. Update introduction to be more engaging
3. Refresh statistics and data to 2025
4. Enhance 2-3 key sections with more detail
5. Add a new "Recent Developments" section (100-150 words)
6. Update conclusion with stronger call-to-action
7. Maintain location references ({{2.city}}, {{2.state}})
8. Improve SEO without keyword stuffing

DO NOT change:
- Core medical information (unless outdated)
- Article structure and headings
- Location-specific examples that are still relevant

OUTPUT: Complete updated article in HTML
```

---

### Module 7C: OpenAI - Light Refresh
**Type:** OpenAI - Create a Completion
**Position:** After Router Route 3
**Name:** "Minor Content Updates"

**Configuration:**
- **Model:** gpt-4-turbo-preview
- **Temperature:** 0.7
- **Max Tokens:** 800
- **Prompt:**
```
TASK: Light refresh of this veterinary article

CURRENT ARTICLE:
Title: {{3.post_title}}
Content: {{3.post_content}}

LOCATION: {{2.city}}, {{2.state}}
KEYWORD: {{2.keyword}}

REQUIREMENTS:
1. Update any dates or time references to 2025
2. Add ONE new paragraph (100-150 words) with fresh information
3. Refresh the introduction (first 2-3 sentences)
4. Update call-to-action with current date/season
5. Fix any outdated statistics if present
6. Ensure location is still prominently mentioned

KEEP everything else the same - this is a minimal update.

OUTPUT: Complete article with minor updates in HTML
```

---

### Module 8: Compare Changes (optional but recommended)
**Type:** Text Parser - Match Pattern
**Position:** After all OpenAI paths converge
**Name:** "Calculate Content Changes"

**Configuration:**
- **Operation:** Compare strings
- **Original text:** `{{stripHTML(3.post_content)}}`
- **New text:** `{{stripHTML(router.updated_content)}}`
- **Output metrics:**
  - Characters changed
  - Percentage difference
  - New word count

**Purpose:** Track how much content was actually changed for reporting

---

### Module 9: Update WordPress Post
**Type:** WordPress - Update a Post
**Position:** After content generation
**Name:** "Publish Refreshed Article"

**Configuration:**
- **Connection:** Your WordPress site
- **Post ID:** `{{2.post_id}}`
- **Post Content:**
```
{{if(exists(7a.choices); 7a.choices[1].message.content;
   if(exists(7b.choices); 7b.choices[1].message.content;
      7c.choices[1].message.content))}}
```
- **Post Title:** Keep same or update:
```
{{3.post_title}}
```
- **Post Status:** publish
- **Update Modified Date:** Yes (automatically updates)

**Optional:** Add custom field to track refresh:
- **Custom Field Name:** `last_ai_refresh`
- **Custom Field Value:** `{{now}}`

---

### Module 10: Update Pinecone Metadata
**Type:** HTTP - Make a request
**Position:** After WordPress update
**Name:** "Update Vector DB Metadata"

**Configuration:**
- **URL:** `https://exemplary-delight-production-91f7.up.railway.app/content/update-metadata`
- **Method:** POST
- **Headers:**
  - `Content-Type`: `application/json`
- **Request Body:**
```json
{
  "content_id": "{{2.content_id}}",
  "metadata_updates": {
    "last_refreshed": "{{now}}",
    "refresh_count": {{2.refresh_count + 1}},
    "refresh_priority": 30,
    "performance_score": {{2.performance_score}},
    "last_refresh_type": "{{router.Refresh Strategy}}"
  }
}
```
- **Parse response:** Yes
- **Timeout:** 30 seconds

**Note:** This resets refresh_priority to low after refresh, so it won't appear in queue again soon

---

### Module 11: Update Google Sheets
**Type:** Google Sheets - Update a Row
**Position:** After Pinecone update
**Name:** "Record Refresh in Sheet"

**Configuration:**
- **Spreadsheet:** Your Google Sheet
- **Sheet:** LP CONTENT
- **Row number:** Search for row where Column W (Post ID) = `{{2.post_id}}`
  - Use "Search Rows" first to find correct row

- **Values:**
  - **Column AE (Last Refreshed):** `{{now}}`
  - **Column AF (Times Reused):** `{{if(exists(2.times_reused); 2.times_reused; 0)}}`
  - **Column AD (Refresh Priority):** `30` (reset after refresh)
  - **Add new Column AJ (Refresh Count):** `{{if(exists(oldval); oldval + 1; 1)}}`
  - **Add new Column AK (Last Refresh Type):** `{{router.Refresh Strategy}}`
  - **Add new Column AL (Content Change %):** `{{8.percentage_difference}}`

---

### Module 12: Send Summary Notification (optional)
**Type:** Email or Slack
**Position:** After all articles processed
**Name:** "Send Refresh Report"

**Configuration:**
- **Trigger:** After iterator completes all items
- **Recipient:** Your email or Slack channel
- **Subject:** `Weekly Content Refresh Complete - {{formatDate(now; "YYYY-MM-DD")}}`
- **Body:**
```
Weekly content refresh completed successfully!

Articles Refreshed: {{length(1.refresh_queue)}}

Summary by Type:
- Major Overhauls: {{count of Route 1}}
- Standard Updates: {{count of Route 2}}
- Light Refreshes: {{count of Route 3}}

Total Content Changed: {{sum of 8.percentage_difference}}%

Next scheduled refresh: {{formatDate(addDays(now; 7); "YYYY-MM-DD")}}

View updated articles in Google Sheets.
```

---

## Railway API Integration Points

### Integration Point 1: Refresh Queue Query
**When:** Weekly on scheduled trigger
**Purpose:** Get prioritized list of content needing refresh
**Data Sent:** Query parameters (limit, min_priority, content_type)
**Data Received:** Array of articles with priority scores and metadata
**Error Handling:** If fails, retry once; if still fails, send alert email

### Integration Point 2: Metadata Update
**When:** After successful WordPress update
**Purpose:** Update article's refresh status in vector database
**Data Sent:** Content ID and updated metadata (last_refreshed, priority reset)
**Data Received:** Confirmation
**Error Handling:** Retry once; log error if fails but don't block workflow

---

## Google Sheets Column Mappings

### Read Operations (LP CONTENT Sheet)
- **W (Post ID):** Read to match article from refresh queue
- **AE (Last Refreshed):** Read current value
- **AD (Refresh Priority):** Read current priority
- **AF (Times Reused):** Read current count

### Write Operations (LP CONTENT Sheet)

**Refresh Tracking Columns:**
- **AD (Refresh Priority):** Write `30` (reset to low priority)
- **AE (Last Refreshed):** Write current timestamp
- **AJ (Refresh Count):** Write incremented count
- **AK (Last Refresh Type):** Write "Major Overhaul", "Update & Enhance", or "Minor Updates"
- **AL (Content Change %):** Write calculated percentage difference

**Performance Columns (update if you track these):**
- **AC (Performance Score):** Update if you have new engagement data
- **AF (Times Reused):** Keep same (only changes when used as source)

---

## Decision Logic

### Refresh Priority Calculation (Performed by Railway API)

**Priority Score = Base Score + Age Penalty + Performance Bonus + Reuse Factor**

**Base Score (30):**
- Starting priority for all content

**Age Penalty (+1 per 30 days):**
- 90 days old: +3
- 180 days old: +6
- 365 days old: +12
- Cap at +20

**Performance Bonus (+0 to +30):**
- High traffic/engagement: +20-30
- Medium traffic: +10-20
- Low traffic: +0-10

**Reuse Factor (+5 per reuse):**
- Article used 3 times as reference: +15
- Indicates high-value content worth maintaining

**Examples:**
- New article (30 days), medium traffic: 30 + 1 + 15 = **46** (low priority)
- Old article (180 days), high traffic: 30 + 6 + 25 = **61** (medium priority)
- Very old (365 days), high traffic, reused 4x: 30 + 12 + 30 + 20 = **92** (critical priority)

---

### Refresh Strategy Flow

```
GET Refresh Queue (Priority >= 70)
    ↓
ITERATE Each Article
    ↓
FETCH Current Content from WordPress
    ↓
ROUTER - Refresh Strategy:
    │
    ├─ Priority >= 90 → MAJOR OVERHAUL
    │   └─ Complete rewrite
    │   └─ 2000-2500 words
    │   └─ Comprehensive update
    │   └─ Cost: ~$0.05
    │
    ├─ Priority 80-89 → STANDARD UPDATE
    │   └─ Targeted section updates
    │   └─ 1000-1500 words changed
    │   └─ Partial rewrite
    │   └─ Cost: ~$0.03
    │
    └─ Priority 70-79 → LIGHT REFRESH
        └─ Minor updates
        └─ 200-400 words changed
        └─ Minimal changes
        └─ Cost: ~$0.01
    ↓
UPDATE WordPress
    ↓
UPDATE Pinecone Metadata (reset priority)
    ↓
UPDATE Google Sheets
    ↓
NEXT Article in Queue
```

---

## Module Connection Flow

### Step-by-Step Module Flow

1. **Schedule Trigger**
   - Runs every Monday at 6:00 AM
   - Output: Timestamp

2. **HTTP: Fetch Priority Refresh List**
   - Input: Query parameters (limit=10, min_priority=70)
   - Calls Railway API /content/refresh-queue
   - Output: Array of up to 10 articles needing refresh

3. **Iterator: Process Each Article**
   - Input: refresh_queue array from Step 2
   - Loops through each article
   - Output: Single article data per iteration

4. **WordPress: Fetch Current Article Content**
   - Input: post_id from iterator
   - Gets current published content
   - Output: Full post data (content, title, metadata)

5. **HTTP: Find Latest Information** (optional)
   - Input: Keyword and location from iterator
   - Searches web for recent information
   - Output: Array of recent search results

6. **Router: Refresh Strategy**
   - Input: refresh_priority from iterator
   - Routes based on priority score
   - Three paths: Major, Standard, Light

7A. **OpenAI: Complete Article Rewrite**
   - Input: Current content, keyword, location
   - Generates completely refreshed article
   - Output: New article content (HTML)
   - **Path:** Route 1 (Priority >= 90)

7B. **OpenAI: Update Key Sections**
   - Input: Current content, keyword, location
   - Updates and enhances key sections
   - Output: Updated article content (HTML)
   - **Path:** Route 2 (Priority 80-89)

7C. **OpenAI: Minor Content Updates**
   - Input: Current content, keyword, location
   - Makes minimal targeted updates
   - Output: Lightly refreshed article (HTML)
   - **Path:** Route 3 (Priority 70-79)

8. **Text Parser: Calculate Content Changes**
   - Input: Original content (Step 4) and new content (Step 7)
   - Compares and calculates differences
   - Output: Percentage changed, word count delta

9. **WordPress: Publish Refreshed Article**
   - Input: New content from whichever route
   - Updates existing WordPress post
   - Output: Updated post confirmation

10. **HTTP: Update Vector DB Metadata**
    - Input: content_id and updated metadata
    - Resets refresh priority, updates timestamp
    - Output: Confirmation

11. **Google Sheets: Record Refresh in Sheet**
    - Input: All data from previous steps
    - Updates tracking columns
    - Output: Sheet updated confirmation

12. **Iterator Loop:**
    - Returns to Step 3 for next article
    - Continues until all articles processed

13. **Email/Slack: Send Refresh Report** (optional)
    - Input: Summary data from all iterations
    - Sends completion notification
    - Output: Email/Slack message sent

---

## Error Handling

### Refresh Queue Fetch Failure
**Scenario:** Railway API timeout or error

**Solution:**
- Add **Error Handler** module after "Fetch Priority Refresh List"
- **Type:** Resume
- **Retry:** 1 attempt after 60 seconds
- If retry fails: Send alert email, end workflow

**Make.com Configuration:**
1. Right-click "Fetch Priority Refresh List" module
2. Add "Error Handler" → "Resume"
3. Set "Maximum number of attempts" to 2
4. Set "Interval between attempts" to 60 seconds
5. Add final error handler → "Email: Send Alert"
   - Subject: "Weekly Refresh Failed - API Error"
   - Body: Include error details
6. End workflow (don't process with empty queue)

---

### WordPress Fetch Failure
**Scenario:** Post not found or API error

**Solution:**
- Add **Error Handler** module after "Fetch Current Article Content"
- **Type:** Ignore
- **Action:** Skip this article, continue to next
- **Log:** Add to error log sheet

**Make.com Configuration:**
1. Right-click "Fetch Current Article Content" module
2. Add "Error Handler" → "Ignore"
3. Add "Google Sheets: Add a Row" in error path:
   - Sheet: Error Log
   - Row data: Post ID, Error, Timestamp
4. Continue to next iteration

---

### OpenAI Generation Failure
**Scenario:** API timeout, rate limit, or content quality issue

**Solution:**
- Add **Error Handler** module after each OpenAI module (7A, 7B, 7C)
- **Type:** Resume
- **Retry:** 2 attempts with 30-second delay
- If all fail: Skip article, log error

**Make.com Configuration:**
1. Right-click each OpenAI module
2. Add "Error Handler" → "Resume"
3. Set "Maximum number of attempts" to 3
4. Set "Interval between attempts" to 30 seconds
5. Add final error handler → "Ignore"
6. Add "Google Sheets: Add a Row" to error log
7. Continue to next article in iterator

---

### WordPress Update Failure
**Scenario:** Publish error, permissions issue, or timeout

**Solution:**
- Add **Error Handler** module after "Publish Refreshed Article"
- **Type:** Resume
- **Retry:** 2 attempts with 30-second delay
- If fails: Save content to sheet for manual publish

**Make.com Configuration:**
1. Right-click "Publish Refreshed Article" module
2. Add "Error Handler" → "Resume"
3. Set retries to 3 with 30-second intervals
4. Add final error handler → "Google Sheets: Update Row"
   - Add column "Pending Refresh Content"
   - Write failed content here
   - Set flag for manual intervention
5. Continue to next article

---

### Pinecone Metadata Update Failure
**Scenario:** Railway API error on metadata update

**Solution:**
- Add **Error Handler** module after "Update Vector DB Metadata"
- **Type:** Ignore
- **Log error:** Article was refreshed in WordPress but not tracked in Pinecone
- **Continue workflow:** Don't block sheet update

**Make.com Configuration:**
1. Right-click "Update Vector DB Metadata" module
2. Add "Error Handler" → "Ignore"
3. Add "Google Sheets: Add a Row" to error log
4. Continue to Step 11 (Sheet update)

---

## Cost Tracking Formulas

### Per-Refresh Cost Calculation

**Refresh costs by type:**

**Major Overhaul (Route 1):**
```
=0.05
```
Full GPT-4 rewrite: ~$0.05

**Standard Update (Route 2):**
```
=0.03
```
Partial rewrite: ~$0.03

**Light Refresh (Route 3):**
```
=0.01
```
Minimal update: ~$0.01

---

### Weekly Refresh Cost Tracking

**Formula for total weekly cost:**
```
=(COUNTIF(AK:AK, "Major Overhaul") * 0.05) +
 (COUNTIF(AK:AK, "Update & Enhance") * 0.03) +
 (COUNTIF(AK:AK, "Minor Updates") * 0.01)
```

**Example (10 articles):**
- 2 major overhauls: 2 × $0.05 = $0.10
- 5 standard updates: 5 × $0.03 = $0.15
- 3 light refreshes: 3 × $0.01 = $0.03
- **Total: $0.28/week = $1.12/month**

---

### ROI Calculation

**Value of Content Refresh:**
- Improved SEO rankings: Estimated 10-20% traffic increase
- Better user engagement: Reduced bounce rate
- Extended content lifespan: Delay need for complete rewrites

**Estimated value per refreshed article:**
- High-traffic article refresh: $5-10 value (retained/increased traffic)
- Medium-traffic: $2-5 value
- Low-traffic: $1-2 value

**ROI Formula:**
```
=(Average Article Value) / (Refresh Cost)
```

**Example:**
- Average article generates $5 of value per refresh (conservative)
- Average refresh cost: $0.03
- **ROI: 167:1 return**

---

### Aggregate Metrics

**Add to Google Sheets summary dashboard:**

**Total Articles Refreshed (All Time):**
```
=COUNTA(FILTER(AJ:AJ, AJ:AJ > 0))
```

**Average Refresh Frequency (days):**
```
=AVERAGE(today() - AE:AE)
```

**Content Freshness Score:**
```
=COUNTIF(AE:AE, ">="&TODAY()-90) / COUNTA(W:W) * 100
```
Percentage of content refreshed in last 90 days

**Refresh Distribution:**
```
Major: =COUNTIF(AK:AK, "Major Overhaul")
Standard: =COUNTIF(AK:AK, "Update & Enhance")
Light: =COUNTIF(AK:AK, "Minor Updates")
```

**Total Refresh Investment:**
```
=SUM(Column for refresh costs)
```

---

## Implementation Checklist

### Pre-Implementation
- [ ] Verify Railway API endpoint `/content/refresh-queue` is working
- [ ] Test endpoint with Postman/curl to see sample response
- [ ] Add new columns to LP CONTENT sheet: AJ, AK, AL
- [ ] Ensure existing columns AD, AE, AF are populated
- [ ] Create Error Log sheet if doesn't exist
- [ ] Backup WordPress database (before making automated updates)

### Module Addition
- [ ] Add "Weekly Refresh Trigger" Schedule module
- [ ] Add "Fetch Priority Refresh List" HTTP module
- [ ] Add "Process Each Article" Iterator
- [ ] Add "Fetch Current Article Content" WordPress module
- [ ] Add "Find Latest Information" HTTP module (optional)
- [ ] Add "Refresh Strategy Router" with 3 routes
- [ ] Add 3 OpenAI modules (Major, Standard, Light)
- [ ] Add "Calculate Content Changes" Text Parser (optional)
- [ ] Add "Publish Refreshed Article" WordPress module
- [ ] Add "Update Vector DB Metadata" HTTP module
- [ ] Add "Record Refresh in Sheet" Google Sheets module
- [ ] Add "Send Refresh Report" Email/Slack module (optional)

### Error Handling
- [ ] Add error handler with retry to refresh queue fetch
- [ ] Add error handler to WordPress fetch (ignore, continue)
- [ ] Add error handler with retry to all 3 OpenAI modules
- [ ] Add error handler with retry to WordPress update
- [ ] Add error handler to Pinecone metadata update (ignore)
- [ ] Connect all error handlers to error logging

### Testing
- [ ] Run workflow manually first (don't wait for schedule)
- [ ] Test with 2-3 articles before full batch
- [ ] Verify each refresh type (major, standard, light)
- [ ] Check WordPress posts are actually updated
- [ ] Verify Pinecone priorities are reset
- [ ] Confirm Google Sheets tracking columns populated
- [ ] Review refreshed content quality manually
- [ ] Test error handlers (temporarily break APIs)

### Validation
- [ ] Review first batch of refreshed articles
- [ ] Check for content quality and accuracy
- [ ] Verify location references still correct
- [ ] Ensure medical information is up-to-date
- [ ] Confirm SEO elements maintained (keywords, headings)
- [ ] Monitor WordPress for any formatting issues
- [ ] Check refresh priority calculation logic

### Scheduling
- [ ] Set schedule for low-traffic time (early morning)
- [ ] Choose appropriate day (Monday recommended)
- [ ] Configure max execution time (30 min sufficient for 10 articles)
- [ ] Set up monitoring/alerts for workflow failures

---

## Troubleshooting Guide

### Issue: Refresh Queue Always Empty
**Possible Causes:**
- All content is recent (< 70 priority score)
- Refresh priorities not being calculated correctly
- min_priority parameter too high

**Solutions:**
1. Lower min_priority parameter to 50 or 60:
   ```
   ?min_priority=50
   ```

2. Check Railway API logs for priority calculation

3. Manually verify article ages in sheet:
   ```
   =TODAY() - AE:AE
   ```
   Should show days since last refresh

4. Force-add articles to queue for testing:
   - Manually set Column AD (Refresh Priority) to 75+ for test articles

---

### Issue: All Articles Getting Same Refresh Type
**Possible Causes:**
- Priority scores bunched in same range
- Router filters not working correctly
- API returning incorrect priorities

**Solutions:**
1. Review priority distribution in response:
   - Check actual priority values in API response
   - Should have spread (70-95 range)

2. Adjust router thresholds if needed:
   - Major: >= 85 (instead of 90)
   - Standard: 75-84 (instead of 80-89)
   - Light: 70-74 (instead of 70-79)

3. Add manual override in sheet:
   - New column "Force Refresh Type"
   - Router checks this first

---

### Issue: Refreshed Content Loses Location Context
**Possible Causes:**
- OpenAI prompt not emphasizing location enough
- Original content had weak location ties
- AI removing city/state mentions

**Solutions:**
1. Strengthen location requirement in prompts:
   ```
   CRITICAL: Mention {{2.city}}, {{2.state}} at least 3 times throughout the article.
   ```

2. Add post-processing validation:
   - Count city mentions in refreshed content
   - If < 3, re-prompt with emphasis

3. Add find/replace to ensure location appears:
   - Replace "veterinary care" with "veterinary care in {{city}}, {{state}}"

---

### Issue: Refreshed Content Too Different from Original
**Possible Causes:**
- OpenAI taking too much creative liberty
- "Major Overhaul" being too aggressive
- Original structure not preserved

**Solutions:**
1. Adjust prompts to preserve more:
   ```
   PRESERVE:
   - All H2 and H3 headings (exact text)
   - Core medical information
   - Overall structure and flow
   ```

2. Lower temperature setting:
   - Change from 0.7 to 0.5 for more consistency

3. Provide more constraints:
   - "Change no more than 40% of content"
   - "Keep all section headings identical"

---

### Issue: WordPress Updates Failing
**Possible Causes:**
- Content too long (exceeding WordPress limits)
- HTML formatting issues
- API authentication expired

**Solutions:**
1. Validate HTML before updating:
   - Add HTML validation module
   - Strip problematic tags

2. Check content length:
   ```
   {{if(length(7a.choices[1].message.content) > 50000; "ERROR"; "OK")}}
   ```
   WordPress typically limits to 65,535 characters

3. Refresh WordPress connection in Make.com

4. Test update with smaller sample content first

---

### Issue: Refresh Costs Higher Than Expected
**Possible Causes:**
- More "Major Overhaul" refreshes than planned
- Token usage higher with GPT-4
- Too many articles in queue

**Solutions:**
1. Reduce queue size:
   - Change limit from 10 to 5 per week
   - Increase min_priority to 75 or 80

2. Prefer lighter refresh types:
   - Adjust router thresholds to favor Standard/Light
   - Reserve Major only for priority >= 95

3. Use GPT-3.5-turbo for Light Refreshes:
   - Cheaper ($0.002 vs $0.05)
   - Still good quality for minor updates

4. Optimize prompts to reduce token usage:
   - Shorter prompts
   - Don't send full original content if not needed

---

## Optimization Tips

### Improving Refresh Quality

1. **A/B Test Refresh Approaches:**
   - Try different prompt styles
   - Compare engagement metrics before/after
   - Refine based on what works

2. **Incorporate Performance Data:**
   - Pass Google Analytics data to OpenAI
   - "This section has 80% bounce rate - improve it"
   - Focus refresh on underperforming areas

3. **Use Examples:**
   - Include example of well-performing article in prompt
   - "Match this style and tone..."

---

### Maximizing Refresh Efficiency

1. **Batch Similar Articles:**
   - Group by category or keyword
   - Reuse research across batch
   - Cache API calls

2. **Prioritize High-Value Content:**
   - Weight traffic heavily in priority calculation
   - Focus on revenue-generating pages
   - Defer low-traffic refreshes

3. **Automate Quality Checks:**
   - Run readability scores after refresh
   - Check keyword density automatically
   - Flag poor refreshes for manual review

---

### Reducing Refresh Frequency Needs

1. **Write Evergreen Initially:**
   - Avoid dated references in new content
   - Use "recent studies" vs "2025 studies"
   - Design for longevity

2. **Modular Updates:**
   - Separate frequently-changing sections (stats, dates)
   - Update these independently without full refresh

3. **Performance Monitoring:**
   - Track when traffic actually declines
   - Adjust refresh triggers based on real data
   - Don't refresh on schedule alone

---

## Advanced Features (Optional)

### Seasonal Refresh Strategy

**Add seasonal considerations to priority:**
- Increase priority for seasonal content before peak season
- Example: "Flea prevention" articles → high priority in spring

**Implementation:**
- Add month check in router
- Boost priority for relevant topics
- Schedule special seasonal refreshes

---

### Personalized Refresh by Category

**Different strategies by content type:**
- Emergency articles: Focus on current protocols
- Preventive care: Update with latest research
- General advice: Refresh examples and anecdotes

**Implementation:**
- Add category-specific prompts
- Different refresh thresholds by category
- Separate queues for different content types

---

### User Feedback Integration

**Incorporate user signals:**
- Comments asking for updates
- Questions about outdated info
- Low ratings or high bounce rates

**Implementation:**
- Parse WordPress comments for keywords like "outdated"
- Integrate Google Analytics bounce rate
- Boost priority based on feedback

---

## Performance Metrics to Track

**Weekly Metrics:**
1. Articles refreshed per week
2. Average refresh priority of queue
3. Distribution of refresh types (major/standard/light)
4. Total refresh cost
5. Average time per refresh

**Monthly Metrics:**
1. Content freshness score (% refreshed in 90 days)
2. Refresh coverage (% of total content refreshed)
3. User engagement changes (before/after refresh)
4. SEO ranking improvements
5. Refresh cost per article

**Quality Metrics:**
1. Manual quality review scores
2. User engagement post-refresh (time on page, bounce rate)
3. Search ranking changes
4. Content change percentage (how much actually changed)
5. Error rate (WordPress update failures, etc.)

---

## Integration with Other Workflows

### Connection to Smart Article Generator (Guide 02)
**Refreshed articles become better references:**
- Updated articles improve similarity matching
- Better performance scores inform generation strategy
- Fresh content library maintains reuse quality

**Action Items:**
1. After refresh, article is automatically re-indexed in Pinecone
2. Performance score updates flow to Generator
3. Refreshed articles preferred as reuse sources

---

### Connection to Article Processor (Guide 03)
**Refresh Manager depends on Processor:**
- Processor indexes initial content
- Refresh Manager updates indexed content
- Both maintain Pinecone database

**Action Items:**
1. Ensure Processor runs before Refresh Manager
2. Verify all articles are indexed before attempting refresh
3. Coordinate metadata schemas between workflows

---

### Connection to City Section Optimizer (Guide 05)
**Refreshed city sections improve reuse:**
- Location pages refreshed for currency
- Climate data updates
- Common sections maintain quality

**Action Items:**
1. Apply refresh logic to location pages too
2. Coordinate location content updates
3. Ensure city-specific info stays current

---

## Next Steps

After implementing the Weekly Refresh Manager:

1. **Initial Setup (Week 1):**
   - Run first manual refresh cycle
   - Review quality of refreshed content
   - Tune prompts and thresholds

2. **Monitoring (Weeks 2-4):**
   - Track refresh queue size trends
   - Monitor costs vs. budget
   - Measure SEO/engagement impacts

3. **Optimization (Month 2):**
   - Adjust priority calculation based on results
   - Refine refresh strategies by content type
   - Implement seasonal adjustments

4. **Scale (Month 3+):**
   - Increase queue size if working well
   - Add advanced features (seasonal, personalized)
   - Integrate with analytics for automated ROI tracking

---

**Last Updated:** 2025-11-04
**Version:** 1.0
**Related Guides:** 02_Smart_Article_Generator_v2, 03_Article_Processor_v2, 05_City_Section_Optimizer
