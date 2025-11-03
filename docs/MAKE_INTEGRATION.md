# Phase 4: Make.com Integration Guide

Complete guide for setting up automated content optimization workflows using Make.com.

## Overview

This integration automates the content creation workflow:
1. Trigger when new location content is needed
2. Call WordPress API to optimize content strategy
3. Branch based on strategy (reuse/localize/generate)
4. Execute appropriate content workflow
5. Store result in WordPress

## Prerequisites

- ✅ Phase 3 completed (WordPress plugin installed and connected)
- ✅ API server running with ngrok tunnel
- ✅ Make.com account (free tier works for testing)
- ✅ WordPress admin access

## Part 1: Make.com Account Setup

### Step 1: Create Make.com Account

1. Go to: https://www.make.com/en/register
2. Sign up with email or Google account
3. Verify email address
4. Choose free plan (1,000 operations/month)

### Step 2: Understand Make.com Basics

**Key Concepts:**
- **Scenario**: An automated workflow (like a Zapier "Zap")
- **Module**: A step in the workflow (API call, condition, etc.)
- **Trigger**: What starts the scenario (webhook, schedule, etc.)
- **Operations**: Each module execution counts as 1 operation

## Part 2: Create Content Optimization Scenario

### Scenario Architecture

```
[Webhook Trigger]
    ↓
[Get Location Data]
    ↓
[Call WordPress Optimize API]
    ↓
[Router: Check Strategy]
    ├─→ [REUSE] → [Get Existing Content] → [Create Draft Post]
    ├─→ [LOCALIZE] → [Get Content] → [Call GPT-4 to Localize] → [Create Draft Post]
    └─→ [GENERATE] → [Call GPT-4 to Generate] → [Create Draft Post]
```

### Step 1: Create New Scenario

1. Log into Make.com dashboard
2. Click **"Create a new scenario"**
3. Name it: `VetNearMe Content Optimizer`

### Step 2: Add Webhook Trigger

1. Click the **+** button to add first module
2. Search for: **"Webhooks"**
3. Select: **"Custom webhook"**
4. Click **"Create a webhook"**
5. Name it: `Content Request Webhook`
6. Copy the webhook URL (looks like: `https://hook.us1.make.com/xxxxx`)
7. Click **"Save"**

**Keep this URL safe - we'll use it to trigger the workflow**

### Step 3: Add HTTP Module to Call WordPress API

1. Click the **+** button after the webhook
2. Search for: **"HTTP"**
3. Select: **"Make a request"**
4. Configure:

**URL:**
```
https://vetnearme.ai/wp-json/vnm-optimizer/v1/optimize
```

**Method:** `POST`

**Headers:**
```
Content-Type: application/json
```

**Body Type:** `Raw`

**Request content:**
```json
{
  "city": "{{1.city}}",
  "state": "{{1.state}}",
  "lat": {{1.lat}},
  "lng": {{1.lng}},
  "section": "{{1.section}}",
  "category": "{{1.category}}"
}
```

**Note:** The `{{1.city}}` syntax pulls data from module 1 (the webhook)

5. Click **"OK"**

### Step 4: Add Router for Strategy Logic

1. Click **+** after the HTTP module
2. Search for: **"Router"**
3. Select **"Router"**
4. This creates 3 branches

### Step 5: Configure Branch 1 - REUSE EXISTING

**Set Filter:**
1. Click the wrench icon between Router and the path
2. Click **"Set up a filter"**
3. Name: `Strategy = Reuse`
4. Condition:
   - Field: `{{2.content_match.strategy}}`
   - Operator: `Equal to`
   - Value: `reuse_existing`
5. Click **"OK"**

**Add Module:**
1. Click **+** on this branch
2. Search for: **"WordPress"**
3. Select: **"Create a Post"**
4. Configure connection to WordPress (enter site URL and credentials)
5. Configure post:
   - **Title**: `{{2.content_match.results[0].title}} - {{1.city}}, {{1.state}}`
   - **Content**: `{{2.content_match.results[0].content}}` (if available, or leave for manual editing)
   - **Status**: `draft` (for review)
   - **Categories**: `{{1.category}}`
6. Click **"OK"**

### Step 6: Configure Branch 2 - LOCALIZE CONTENT

**Set Filter:**
1. Click wrench icon
2. Name: `Strategy = Localize`
3. Condition:
   - Field: `{{2.content_match.strategy}}`
   - Operator: `Equal to`
   - Value: `localize_content`
4. Click **"OK"**

**Add OpenAI Module:**
1. Click **+** on this branch
2. Search for: **"OpenAI"**
3. Select: **"Create a Completion"** (or "Create a Chat Completion" for GPT-4)
4. Configure:
   - **Model**: `gpt-4` or `gpt-3.5-turbo`
   - **Messages**: Array with:
     ```
     Role: system
     Content: You are a veterinary content writer. Localize the following content for a new location, keeping the structure but adapting location-specific details, climate considerations, and local hazards.

     Role: user
     Content: Original content: {{2.content_match.results[0].content}}

     Location: {{1.city}}, {{1.state}}
     Climate Zone: {{2.location_profile.climate_zone}}
     Seasonal Hazards: {{2.location_profile.seasonal_hazards}}
     Year-round Hazards: {{2.location_profile.year_round_hazards}}

     Please rewrite this content for the new location.
     ```
   - **Max Tokens**: `2000`
   - **Temperature**: `0.7`

**Add WordPress Module:**
1. Click **+** after OpenAI
2. Search for: **"WordPress"**
3. Select: **"Create a Post"**
4. Configure:
   - **Title**: `{{2.content_match.results[0].title}} - {{1.city}}, {{1.state}}`
   - **Content**: `{{3.choices[0].message.content}}` (GPT-4 output)
   - **Status**: `draft`
   - **Categories**: `{{1.category}}`

### Step 7: Configure Branch 3 - GENERATE NEW

**Set Filter:**
1. Click wrench icon
2. Name: `Strategy = Generate`
3. Condition:
   - Field: `{{2.content_match.strategy}}`
   - Operator: `Equal to`
   - Value: `generate_new`
4. Click **"OK"**

**Add OpenAI Module:**
1. Click **+** on this branch
2. Search for: **"OpenAI"**
3. Select: **"Create a Completion"**
4. Configure:
   - **Model**: `gpt-4`
   - **Messages**:
     ```
     Role: system
     Content: You are an expert veterinary content writer specializing in location-specific pet care advice.

     Role: user
     Content: Write a comprehensive article about {{1.section}} veterinary care for {{1.city}}, {{1.state}}.

     Location Details:
     - Climate Zone: {{2.location_profile.climate_zone}}
     - Climate: Summer highs {{2.location_profile.climate_details.summer_high}}°F, Winter lows {{2.location_profile.climate_details.winter_low}}°F
     - Geographic Features: {{2.location_profile.geographic_features}}
     - Seasonal Hazards: {{2.location_profile.seasonal_hazards}}
     - Year-round Hazards: {{2.location_profile.year_round_hazards}}

     Category: {{1.category}}

     Write a 800-1000 word article that includes:
     1. Introduction relevant to {{1.city}}
     2. Location-specific concerns
     3. Climate-related health issues
     4. Local hazards and prevention
     5. When to seek care
     6. Conclusion with local relevance

     Use a professional, caring tone.
     ```
   - **Max Tokens**: `2500`
   - **Temperature**: `0.8`

**Add WordPress Module:**
1. Click **+** after OpenAI
2. **"Create a Post"**
3. Configure same as Branch 2

### Step 8: Save Scenario

1. Click **"Save"** (bottom left)
2. Toggle **"Scheduling"** to ON
3. Set schedule: **"On demand"** (or set a schedule if needed)

## Part 3: Test the Scenario

### Test 1: Manual Webhook Test

1. Click **"Run once"** in Make.com
2. Scenario waits for webhook data
3. Open a new terminal or use an API tool
4. Send test webhook:

```bash
curl -X POST 'https://hook.us1.make.com/YOUR_WEBHOOK_ID' \
  -H 'Content-Type: application/json' \
  -d '{
    "city": "Miami",
    "state": "FL",
    "lat": 25.7617,
    "lng": -80.1918,
    "section": "emergency",
    "category": "Emergency Care"
  }'
```

5. Watch the scenario execute in Make.com
6. Check each module's output
7. Verify draft post created in WordPress

### Test 2: Verify Each Branch

**Test Reuse Strategy:**
- Use Tampa, FL (should have high similarity)
- Expect: Branch 1 executes

**Test Localize Strategy:**
- Use a city with moderate similarity
- Expect: Branch 2 executes with GPT-4 localization

**Test Generate Strategy:**
- Use a completely new location
- Lower similarity threshold in WordPress settings temporarily
- Expect: Branch 3 executes with full GPT-4 generation

## Part 4: Production Configuration

### Set Up API Key Authentication

1. **Generate Secure API Key:**
```bash
openssl rand -hex 32
```

2. **Add to WordPress:**
   - Go to: VNM Optimizer → Settings
   - Add API key to **"Make.com API Key"** field
   - Save

3. **Update Make.com HTTP Module:**
   - Edit the HTTP "Make a request" module
   - Add header:
     ```
     X-API-Key: your-generated-api-key
     ```

### Set Up Error Handling

1. After each HTTP module, click **+**
2. Add **"Error Handler"**
3. Configure notification (email, Slack, etc.)

### Monitor Operations Usage

- Free tier: 1,000 operations/month
- Each module execution = 1 operation
- This scenario uses 3-5 operations per run
- ~200-300 content pieces per month on free tier

## Part 5: Advanced Workflows

### Workflow 1: Batch Content Generation

**Use Case:** Generate content for multiple cities at once

1. Create new scenario: `Batch Content Generator`
2. Add **"Iterator"** module
3. Feed it an array of cities
4. Loop through each city calling the optimization API

### Workflow 2: Content Refresh Queue

**Use Case:** Automatically refresh old content for SEO

1. Create scenario: `Content Refresh Manager`
2. Schedule: Weekly
3. Call API: `GET /content/refresh-queue`
4. For each article needing refresh:
   - Get original content
   - Call GPT-4 to update with latest info
   - Update WordPress post

### Workflow 3: Performance Monitoring

**Use Case:** Track cost savings and optimization metrics

1. Create scenario: `Performance Dashboard`
2. Schedule: Daily
3. Call API: `GET /stats`
4. Send to Google Sheets or Airtable
5. Create charts for stakeholders

## Troubleshooting

### Issue: Webhook Not Triggering

**Solution:**
- Check webhook URL is correct
- Verify JSON format in request body
- Check Make.com scenario is **ON** and waiting

### Issue: WordPress API Returns 401/403

**Solution:**
- Verify API key in WordPress settings
- Check X-API-Key header in Make.com
- Ensure WordPress plugin is activated

### Issue: ngrok URL Not Working in Make.com

**Problem:** ngrok tunnel closed or expired

**Solutions:**
1. **For Development:**
   - Restart ngrok: `ngrok http --domain=preconcurrent-next-erika.ngrok-free.dev 8080`
   - Update WordPress API URL if needed

2. **For Production:**
   - Deploy API to permanent server (AWS, DigitalOcean, etc.)
   - Update WordPress settings with production URL

### Issue: GPT-4 Timeout

**Solution:**
- Increase timeout in HTTP module settings (60+ seconds)
- Consider using `gpt-3.5-turbo` for faster responses
- Break long content into chunks

## Cost Optimization

### OpenAI API Costs

**GPT-4 Pricing (as of 2024):**
- Input: $0.03/1K tokens
- Output: $0.06/1K tokens
- Avg article: ~$0.50 for localize, ~$1.50 for generate

**GPT-3.5-Turbo Pricing:**
- Input: $0.0015/1K tokens
- Output: $0.002/1K tokens
- Avg article: ~$0.05 for localize, ~$0.15 for generate

**Optimization Strategy:**
- Use GPT-3.5-Turbo for localization (85% cost savings vs generation)
- Reserve GPT-4 for new content generation only
- Aggressive reuse strategy maximizes savings

### Make.com Operations

**Free Tier:** 1,000 ops/month = $0
**Paid Tier:** $9/month = 10,000 ops

**Calculate your needs:**
- 100 cities × 5 sections = 500 scenarios
- ~3 operations per scenario = 1,500 operations
- Need: Core plan ($9/month)

## Success Metrics

Track these metrics to measure success:

1. **Content Reuse Rate**
   - Target: >40%
   - Check: VNM Optimizer dashboard

2. **Cost per Article**
   - Baseline: $6/article (full GPT-4 generation)
   - Target: <$1/article (with optimization)
   - Savings: 85%

3. **Time to Publish**
   - Manual: 2-4 hours per article
   - Automated: 2-5 minutes per article
   - Time savings: 95%

4. **Content Quality**
   - Check draft posts for accuracy
   - Verify location-specific information
   - Adjust prompts as needed

## Next Steps After Phase 4

Once Make.com integration is working:

1. **Scale to More Locations**
   - Create city list in Google Sheets
   - Connect to Make.com
   - Batch generate content

2. **Implement Content Calendar**
   - Schedule seasonal content
   - Rotate through categories
   - Maintain publishing cadence

3. **Add Quality Checks**
   - Grammar/spell check module
   - Fact verification
   - SEO optimization

4. **Monitor and Optimize**
   - Review cost savings weekly
   - Tune similarity thresholds
   - Refine GPT prompts

---

**Phase 4 Complete!**

Your content optimization system is now fully automated with 85% cost reduction.
