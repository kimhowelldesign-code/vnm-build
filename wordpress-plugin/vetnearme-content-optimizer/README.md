# VetNearMe Content Optimizer WordPress Plugin

AI-powered WordPress plugin that reduces content generation costs by 85% through intelligent content reuse and optimization.

## Overview

The VetNearMe Content Optimizer integrates your WordPress site with the VetNearMe Content API to provide intelligent content recommendations based on location similarity, climate zones, and existing content analysis.

### Key Features

- **85% Cost Reduction**: Automatically identifies opportunities to reuse existing content
- **Smart Content Matching**: Uses AI-powered vector similarity search
- **Location Intelligence**: Analyzes climate zones, hazards, and geographic features
- **REST API Integration**: Seamless integration with Make.com automation
- **Real-time Dashboard**: Monitor reuse rates, cost savings, and performance
- **Automatic Content Storage**: Stores published content for future reuse
- **Strategy Recommendations**: Suggests reuse, localize, or generate new content

## Requirements

- WordPress 5.8 or higher
- PHP 7.4 or higher
- VetNearMe Content API running (see API setup)
- HTTPS enabled (recommended for production)

## Installation

### Method 1: Manual Upload

1. Download the plugin files
2. Upload the `vetnearme-content-optimizer` folder to `/wp-content/plugins/`
3. Activate the plugin through the 'Plugins' menu in WordPress
4. Configure settings in 'VNM Optimizer > Settings'

### Method 2: FTP

1. Connect to your server via FTP
2. Navigate to `/wp-content/plugins/`
3. Upload the `vetnearme-content-optimizer` folder
4. Activate via WordPress admin

### Method 3: SSH

```bash
cd /var/www/html/wp-content/plugins
# Upload plugin files
sudo chown -R www-data:www-data vetnearme-content-optimizer
sudo chmod -R 755 vetnearme-content-optimizer
```

## Configuration

### Initial Setup

1. Go to **WordPress Admin > VNM Optimizer > Settings**
2. Configure the following:

#### API Settings

**API Endpoint URL** (Required)
```
http://your-api-server:8080
```
- For local development: `http://localhost:8080`
- For production: `https://api.vetnearme.ai`

**Make.com API Key** (Optional)
```
your-secure-api-key-here
```
- Used for authenticating Make.com requests
- Generate a secure random key
- Leave empty for development

#### Threshold Settings

**Reuse Threshold** (Default: 0.85)
- Minimum similarity score to reuse content as-is
- Range: 0.0 to 1.0
- Higher = more strict matching

**Localize Threshold** (Default: 0.60)
- Minimum similarity to localize existing content
- Content between localize and reuse thresholds will be customized
- Lower = more content localization opportunities

#### Features

**Auto-Store Content** (Recommended: Enabled)
- Automatically store published posts in vector database
- Enables content reuse for future cities
- Disable if you want manual control

### Verify Configuration

Click **Test Connection** on the main dashboard to verify API connectivity.

## Usage

### For Make.com Integration

The plugin provides REST API endpoints for automation:

#### Content Optimization Endpoint

```
POST https://vetnearme.ai/wp-json/vnm-optimizer/v1/optimize
```

**Headers:**
```
Content-Type: application/json
X-API-Key: your-make-api-key
```

**Request Body:**
```json
{
  "city": "Tampa",
  "state": "FL",
  "lat": 27.9506,
  "lng": -82.4572,
  "section": "emergency",
  "category": "Emergency Care"
}
```

**Response:**
```json
{
  "success": true,
  "location_profile": {
    "city": "Tampa",
    "state": "FL",
    "climate_zone": "humid subtropical",
    "geographic_features": ["coastal", "urban"],
    "seasonal_hazards": ["hurricanes", "extreme heat"],
    "year_round_hazards": ["high humidity", "mosquitoes", "ticks"]
  },
  "content_match": {
    "strategy": "reuse_existing",
    "results": [
      {
        "content_id": "abc123",
        "similarity": 0.92,
        "title": "Emergency Pet Care in Orlando",
        "category": "Emergency Care",
        "cities_used": ["Orlando", "Jacksonville"]
      }
    ],
    "recommendation": "High similarity (92%). Reuse existing content."
  },
  "recommendation": {
    "action": "Reuse existing content",
    "cost_saved": 5.00,
    "description": "High similarity (92%). Reuse existing content with minimal changes."
  }
}
```

#### Statistics Endpoint

```
GET https://vetnearme.ai/wp-json/vnm-optimizer/v1/stats
```

**Response:**
```json
{
  "total_content": 150,
  "total_decisions": 75,
  "reuse_rate": 85.5,
  "total_cost_saved": 320.50,
  "avg_similarity_score": 0.8234,
  "total_posts": 150,
  "total_pages": 12,
  "plugin_version": "1.0.0"
}
```

### Manual Content Analysis

While the plugin is primarily designed for Make.com automation, you can manually trigger content analysis:

1. Create/edit a post
2. The plugin automatically stores it on publish
3. View strategy decisions in the database or via API

## Dashboard

### Main Dashboard

Access: **WordPress Admin > VNM Optimizer**

**Metrics Displayed:**
- Content Reuse Rate (target: >70%)
- Monthly Cost Savings
- Total Content in Database
- Average Similarity Score

**Features:**
- Real-time stats (auto-refresh every 30s)
- API connection test
- Visual performance indicators

### Settings Page

Access: **WordPress Admin > VNM Optimizer > Settings**

Configure all plugin options and test API connectivity.

## Database Schema

The plugin creates one custom table:

### `wp_vnm_strategy_log`

Tracks all content optimization decisions.

```sql
CREATE TABLE wp_vnm_strategy_log (
  id bigint(20) NOT NULL AUTO_INCREMENT,
  city varchar(100) NOT NULL,
  state varchar(2) NOT NULL,
  section varchar(100) NOT NULL,
  category varchar(100),
  strategy varchar(50) NOT NULL,
  similarity_score decimal(5,4),
  created_at datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY city_state (city,state),
  KEY strategy (strategy),
  KEY created_at (created_at)
);
```

## Strategy Decision Logic

The plugin uses the following logic to determine content strategy:

### 1. Reuse Existing (Similarity > 85%)
- **Action**: Use existing content as-is
- **Cost Saved**: $5.00
- **Use Case**: Same climate zone, very similar location
- **Example**: Tampa → Orlando (both humid subtropical, coastal FL)

### 2. Localize Content (Similarity 60-85%)
- **Action**: Customize existing content for new location
- **Cost Saved**: $4.00
- **Use Case**: Similar climate, different region
- **Example**: Tampa, FL → Houston, TX (both humid subtropical)

### 3. Generate New (Similarity < 60%)
- **Action**: Create entirely new content
- **Cost Saved**: $0.00
- **Use Case**: Different climate zone or unique requirements
- **Example**: Tampa, FL → Boise, ID (different climates)

## Hooks & Filters

### Actions

**Content Storage Hook:**
```php
do_action('vnm_content_stored', $post_id, $content_id, $response);
```

**Strategy Decision Hook:**
```php
do_action('vnm_strategy_decision', $city, $state, $strategy, $similarity);
```

### Filters

**Modify API URL:**
```php
add_filter('vnm_api_url', function($url) {
    return 'https://custom-api-url.com';
});
```

**Customize Reuse Threshold:**
```php
add_filter('vnm_reuse_threshold', function($threshold) {
    return 0.90; // More strict
});
```

**Filter Climate Zone Extraction:**
```php
add_filter('vnm_extract_climate_zones', function($zones, $title) {
    // Custom logic
    return $zones;
}, 10, 2);
```

## Troubleshooting

### Plugin Activation Issues

**Error: "Table already exists"**
- Safe to ignore - table creation is idempotent
- Deactivate and reactivate if needed

**Error: "Cannot connect to API"**
- Verify API is running: `curl http://localhost:8080/health`
- Check firewall settings
- Verify API URL in settings

### API Connection

**Test Connection Fails**
1. Verify API server is running
2. Check API URL is correct
3. Ensure firewall allows connections
4. Check WordPress debug log: `/wp-content/debug.log`

**Enable Debug Logging:**
```php
// In wp-config.php
define('WP_DEBUG', true);
define('WP_DEBUG_LOG', true);
define('WP_DEBUG_DISPLAY', false);
```

### Content Not Being Stored

**Check:**
1. Auto-Store Content is enabled in settings
2. Post status is 'publish' (drafts are not stored)
3. API endpoint `/content/store` is working
4. Review WordPress error logs

### Make.com Integration Issues

**401 Unauthorized**
- Check API key is configured in Settings
- Verify X-API-Key header in request
- Regenerate API key if needed

**500 Internal Server Error**
- Check API server logs
- Verify all required fields in request
- Test endpoint with curl

## Security

### API Key

Generate a secure random key for production:

```bash
# Linux/Mac
openssl rand -hex 32

# Or use online generator
# https://randomkeygen.com/
```

### Permissions

The plugin requires:
- `manage_options` capability for settings
- REST API access for Make.com integration
- Database write permissions for logging

### Best Practices

1. **Use HTTPS** in production
2. **Rotate API keys** periodically
3. **Monitor logs** for suspicious activity
4. **Limit API rate** in production (use nginx/Apache rate limiting)
5. **Backup database** regularly

## Performance

### Optimization Tips

1. **Caching**: Plugin respects WordPress object cache
2. **Async Processing**: API calls are asynchronous where possible
3. **Database Indexing**: Custom table has optimized indexes
4. **Rate Limiting**: Configure on API server

### Resource Usage

- Memory: ~5MB typical, ~10MB peak
- Database: Minimal impact, indexed queries
- API Calls: ~2-3 per content optimization request

## Changelog

### Version 1.0.0 (2024-10-31)
- Initial release
- Core content optimization functionality
- REST API endpoints for Make.com
- Admin dashboard with real-time stats
- Automatic content storage
- Location profiling integration
- Strategy decision logging

## Support

### Documentation
- Full API Docs: `/docs/API.md`
- Installation Guide: `/docs/INSTALLATION.md`
- Phase 3 Report: `/docs/PHASE3_COMPLETE.md`

### Contact
- Technical Issues: Create GitHub issue
- WordPress Specific: Check plugin error logs
- API Issues: Review API server logs

## License

GPL v2 or later

---

**Built for VetNearMe.ai**
Intelligent Content Optimization - 85% Cost Reduction
