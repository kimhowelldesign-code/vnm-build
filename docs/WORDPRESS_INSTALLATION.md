# WordPress Plugin Installation Guide

Complete step-by-step guide for installing the VetNearMe Content Optimizer WordPress plugin.

## Pre-Installation Checklist

Before installing the plugin, ensure you have:

- ✅ WordPress 5.8 or higher
- ✅ PHP 7.4 or higher
- ✅ Admin access to WordPress
- ✅ FTP/SSH access to server (for manual installation)
- ✅ VetNearMe Content API running
- ✅ HTTPS enabled (recommended for production)

## Installation Methods

### Method 1: Manual Upload via WordPress Admin (Easiest)

1. **Prepare Plugin Files**
   ```bash
   # Navigate to plugin directory
   cd wordpress-plugin/

   # Create zip file
   zip -r vetnearme-content-optimizer.zip vetnearme-content-optimizer/
   ```

2. **Upload to WordPress**
   - Log into WordPress Admin
   - Navigate to **Plugins > Add New**
   - Click **Upload Plugin**
   - Choose `vetnearme-content-optimizer.zip`
   - Click **Install Now**

3. **Activate Plugin**
   - Click **Activate Plugin**
   - You should see "VNM Optimizer" in the sidebar

### Method 2: FTP Upload

1. **Connect via FTP**
   ```
   Host: ftp.vetnearme.ai
   Username: your-ftp-username
   Password: your-ftp-password
   Port: 21 (or 22 for SFTP)
   ```

2. **Navigate to Plugins Directory**
   ```
   /public_html/wp-content/plugins/
   ```

3. **Upload Plugin Folder**
   - Upload entire `vetnearme-content-optimizer` folder
   - Verify all files uploaded successfully

4. **Set Permissions**
   ```bash
   # Files: 644
   # Directories: 755
   ```

5. **Activate via WordPress Admin**
   - Go to **Plugins** page
   - Find **VetNearMe Content Optimizer**
   - Click **Activate**

### Method 3: SSH Installation (Recommended for Production)

1. **Connect to Server**
   ```bash
   ssh user@vetnearme.ai
   ```

2. **Navigate to Plugins Directory**
   ```bash
   cd /var/www/html/wp-content/plugins
   ```

3. **Upload Plugin Files**
   ```bash
   # Option A: If you have the files locally, use scp
   # From your local machine:
   scp -r wordpress-plugin/vetnearme-content-optimizer/ user@vetnearme.ai:/var/www/html/wp-content/plugins/

   # Option B: If files are in repo, clone or copy them
   # Copy from your build directory
   cp -r /path/to/vnm-build/wordpress-plugin/vetnearme-content-optimizer ./
   ```

4. **Set Correct Permissions**
   ```bash
   # Set ownership to web server user
   sudo chown -R www-data:www-data vetnearme-content-optimizer

   # Set directory permissions
   sudo find vetnearme-content-optimizer -type d -exec chmod 755 {} \;

   # Set file permissions
   sudo find vetnearme-content-optimizer -type f -exec chmod 644 {} \;
   ```

5. **Verify Installation**
   ```bash
   ls -la vetnearme-content-optimizer/
   ```

   You should see:
   ```
   drwxr-xr-x  5 www-data www-data   160 Oct 31 12:00 .
   drwxr-xr-x 25 www-data www-data   800 Oct 31 12:00 ..
   drwxr-xr-x  2 www-data www-data    64 Oct 31 12:00 assets
   -rw-r--r--  1 www-data www-data 35000 Oct 31 12:00 vetnearme-content-optimizer.php
   -rw-r--r--  1 www-data www-data 15000 Oct 31 12:00 README.md
   ```

6. **Activate Plugin**
   - Go to WordPress Admin > Plugins
   - Click **Activate** on VetNearMe Content Optimizer

## Post-Installation Configuration

### Step 1: Access Plugin Settings

1. Log into WordPress Admin
2. Navigate to **VNM Optimizer > Settings**

### Step 2: Configure API Connection

**API Endpoint URL**
```
http://localhost:8080
```
*For production, use your deployed API URL (e.g., https://api.vetnearme.ai)*

**Make.com API Key** (Optional for now)
```
# Generate a secure key:
openssl rand -hex 32

# Or leave empty for development
```

### Step 3: Configure Thresholds

**Reuse Threshold**: `0.85`
- Content with >85% similarity will be reused as-is

**Localize Threshold**: `0.60`
- Content with 60-85% similarity will be localized

### Step 4: Enable Auto-Storage

☑️ **Auto-Store Content** (Recommended: Checked)
- Automatically stores published posts in vector database

### Step 5: Save Settings

Click **Save Changes**

### Step 6: Test Connection

1. Navigate to **VNM Optimizer** (main dashboard)
2. Click **Test Connection** button
3. Verify you see: **✓ Connected!**

Expected successful response:
```
✓ Connected!
API Status: healthy
Service: VetNearMe Content API
Version: 1.0.0
```

## Verification Steps

### 1. Check Plugin Activation

```bash
# Via WordPress CLI (if installed)
wp plugin list

# Should show:
# vetnearme-content-optimizer  active  1.0.0
```

### 2. Check Database Table

```bash
# Connect to MySQL
mysql -u root -p wordpress_db

# Check table exists
SHOW TABLES LIKE 'wp_vnm_strategy_log';

# View table structure
DESCRIBE wp_vnm_strategy_log;

# Exit
exit;
```

### 3. Check REST API Endpoints

```bash
# Test optimize endpoint
curl -X POST 'https://vetnearme.ai/wp-json/vnm-optimizer/v1/optimize' \
  -H 'Content-Type: application/json' \
  -d '{
    "city": "Tampa",
    "state": "FL",
    "lat": 27.9506,
    "lng": -82.4572,
    "section": "emergency"
  }'

# Test stats endpoint
curl 'https://vetnearme.ai/wp-json/vnm-optimizer/v1/stats'

# Test connection endpoint
curl 'https://vetnearme.ai/wp-json/vnm-optimizer/v1/test'
```

### 4. Check Dashboard

1. Go to **VNM Optimizer** dashboard
2. Verify metrics are loading
3. Stats should display (may be 0 initially)

## Troubleshooting Installation

### Issue: Plugin Not Appearing in WordPress

**Cause**: Incorrect file structure or permissions

**Solution**:
```bash
# Check plugin directory structure
cd /var/www/html/wp-content/plugins/
ls -la vetnearme-content-optimizer/

# Ensure main PHP file exists
ls -la vetnearme-content-optimizer/vetnearme-content-optimizer.php

# Fix permissions if needed
sudo chown -R www-data:www-data vetnearme-content-optimizer
sudo chmod 755 vetnearme-content-optimizer
sudo chmod 644 vetnearme-content-optimizer/*.php
```

### Issue: White Screen After Activation

**Cause**: PHP error in plugin code

**Solution**:
1. Enable WordPress debug mode:
```php
// Add to wp-config.php
define('WP_DEBUG', true);
define('WP_DEBUG_LOG', true);
define('WP_DEBUG_DISPLAY', false);
```

2. Check error log:
```bash
tail -f /var/www/html/wp-content/debug.log
```

3. If there's a fatal error, deactivate via database:
```sql
mysql -u root -p wordpress_db
UPDATE wp_options SET option_value = ''
WHERE option_name = 'active_plugins';
```

### Issue: Database Table Not Created

**Cause**: Activation hook didn't run or DB permissions issue

**Solution**:
```bash
# Manual table creation
mysql -u root -p wordpress_db

# Run this SQL:
CREATE TABLE IF NOT EXISTS wp_vnm_strategy_log (
  id bigint(20) NOT NULL AUTO_INCREMENT,
  city varchar(100) NOT NULL,
  state varchar(2) NOT NULL,
  section varchar(100) NOT NULL,
  category varchar(100),
  strategy varchar(50) NOT NULL,
  similarity_score decimal(5,4),
  created_at datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY  (id),
  KEY city_state (city,state),
  KEY strategy (strategy),
  KEY created_at (created_at)
);

# Verify
SHOW TABLES LIKE 'wp_vnm_strategy_log';
```

### Issue: API Connection Test Fails

**Cause**: API not running or firewall blocking

**Solutions**:

1. **Verify API is running**:
```bash
curl http://localhost:8080/health
```

2. **Check firewall** (if using UFW):
```bash
sudo ufw status
sudo ufw allow 8080/tcp  # If needed
```

3. **Test from WordPress server**:
```bash
# SSH into WordPress server
curl http://api-server:8080/health
```

4. **Check WordPress can reach API**:
```php
// Add to functions.php temporarily
add_action('admin_init', function() {
    $response = wp_remote_get('http://localhost:8080/health');
    error_log('API Response: ' . print_r($response, true));
});
```

### Issue: Assets (CSS/JS) Not Loading

**Cause**: Incorrect file paths or permissions

**Solution**:
```bash
# Check assets directory
ls -la wordpress-plugin/vetnearme-content-optimizer/assets/

# Should have:
# admin.css
# admin.js

# Fix permissions
sudo chmod 644 vetnearme-content-optimizer/assets/*
```

## Security Hardening

### 1. Generate Secure API Key

```bash
# Generate 256-bit key
openssl rand -hex 32

# Example output:
# a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0
```

Add to **VNM Optimizer > Settings > Make.com API Key**

### 2. Restrict API Access

Add to `.htaccess` or nginx config:
```apache
# Apache
<Files "xmlrpc.php">
    Order Deny,Allow
    Deny from all
    Allow from 192.168.1.0/24  # Your Make.com IP range
</Files>
```

```nginx
# Nginx
location = /xmlrpc.php {
    allow 192.168.1.0/24;  # Your Make.com IP range
    deny all;
}
```

### 3. Enable HTTPS

Ensure your WordPress site uses HTTPS:
```php
// In wp-config.php
define('FORCE_SSL_ADMIN', true);
```

### 4. Regular Updates

Keep the plugin updated:
- Check for updates monthly
- Test on staging site first
- Backup database before updating

## Backup Recommendations

### Before Installation

```bash
# Backup WordPress files
tar -czf wordpress-backup-$(date +%Y%m%d).tar.gz /var/www/html

# Backup database
mysqldump -u root -p wordpress_db > wordpress-backup-$(date +%Y%m%d).sql
```

### Regular Backups

Set up automated backups:
```bash
# Add to crontab
0 2 * * * /usr/local/bin/backup-wordpress.sh
```

## Post-Installation Testing

### 1. Test Content Storage

1. Create a new post
2. Publish it
3. Check if it appears in vector database:
```bash
curl http://localhost:8080/stats
# Should show increased total_content count
```

### 2. Test Optimization Endpoint

```bash
curl -X POST 'https://vetnearme.ai/wp-json/vnm-optimizer/v1/optimize' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: your-api-key' \
  -d '{
    "city": "Tampa",
    "state": "FL",
    "lat": 27.9506,
    "lng": -82.4572,
    "section": "emergency",
    "category": "Emergency Care"
  }' | jq '.'
```

### 3. Monitor Logs

```bash
# WordPress error log
tail -f /var/www/html/wp-content/debug.log

# Web server error log
sudo tail -f /var/log/nginx/error.log
# or
sudo tail -f /var/log/apache2/error.log
```

## Success Criteria

Installation is successful when:

- ✅ Plugin appears in WordPress Plugins list
- ✅ Plugin activates without errors
- ✅ Database table `wp_vnm_strategy_log` exists
- ✅ Dashboard shows "VNM Optimizer" menu
- ✅ Settings page accessible
- ✅ **Test Connection** returns success
- ✅ REST API endpoints respond correctly
- ✅ Published posts stored automatically (if enabled)

## Next Steps

After successful installation:

1. **Connect Make.com** - Set up automation workflows
2. **Migrate Content** - Store existing posts in vector database
3. **Test Workflows** - Run through complete content optimization flow
4. **Monitor Performance** - Watch dashboard metrics
5. **Configure Alerts** - Set up monitoring for production

## Support

If you encounter issues:

1. Check **Troubleshooting** section above
2. Review `/wp-content/debug.log`
3. Test API connectivity manually
4. Verify all requirements met
5. Check plugin README.md for detailed docs

---

**Installation Complete!**

Your WordPress site is now ready to optimize content with 85% cost reduction.
