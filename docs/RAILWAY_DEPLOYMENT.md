# Railway Deployment Guide

Complete guide for deploying the VetNearMe Content API to Railway.app

## Prerequisites

- ✅ Railway account (railway.app)
- ✅ GitHub account (for automatic deployments)
- ✅ Git installed locally

## Step 1: Push Code to GitHub

### Option A: Create New Repository

1. **Go to GitHub** and create a new repository:
   - Name: `vetnearme-content-api`
   - Visibility: Private (recommended)
   - Don't initialize with README (we have one)

2. **Initialize Git in your project** (if not already):
   ```bash
   cd /Users/kim/Library/Mobile\ Documents/com~apple~CloudDocs/WIP\ Creative/Sites/Pets/vetnearme.ai/vnm-build
   git init
   ```

3. **Create .gitignore** (already exists, verify it includes):
   ```
   __pycache__/
   *.pyc
   .env
   database/*.db
   venv/
   .DS_Store
   ```

4. **Add and commit files**:
   ```bash
   git add .
   git commit -m "Initial commit - VetNearMe Content API"
   ```

5. **Push to GitHub**:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/vetnearme-content-api.git
   git branch -M main
   git push -u origin main
   ```

### Option B: Use Existing Repository

If code is already in GitHub, skip to Step 2.

## Step 2: Deploy to Railway

### 2.1 Create New Project

1. **Log into Railway**: https://railway.app
2. **Click "New Project"**
3. **Select "Deploy from GitHub repo"**
4. **Authorize Railway** to access your GitHub (if first time)
5. **Select your repository**: `vetnearme-content-api`
6. Railway will automatically detect it's a Python app

### 2.2 Configure Environment Variables

Railway needs the same environment variables from your `.env` file:

1. **Click on your service** (the deployed app)
2. **Go to "Variables" tab**
3. **Add these variables**:

**Required:**
```
ENVIRONMENT=production
API_HOST=0.0.0.0
API_PORT=$PORT
DATABASE_URL=sqlite:///./database/vetnearme.db
```

**Optional (for Pinecone - add later):**
```
PINECONE_API_KEY=your_key_here
PINECONE_ENVIRONMENT=your_env_here
PINECONE_INDEX_NAME=vetnearme-content
```

**Optional (for Make.com auth):**
```
MAKE_API_KEY=your_generated_key_here
```

### 2.3 Configure Build Settings

Railway should auto-detect everything, but verify:

1. **Build Command**: *(Auto-detected from requirements.txt)*
2. **Start Command**: *(Reads from Procfile or railway.json)*
   ```
   uvicorn api.main:app --host 0.0.0.0 --port $PORT
   ```
3. **Health Check Path**: `/health`

### 2.4 Deploy

1. **Click "Deploy"** (if not auto-deployed)
2. **Watch the build logs**:
   - Installing dependencies
   - Building application
   - Starting server
3. **Wait for "Deployed" status** (usually 2-3 minutes)

### 2.5 Get Your Production URL

1. **Go to "Settings" tab**
2. **Scroll to "Domains" section**
3. **Click "Generate Domain"**
4. Railway will give you a URL like:
   ```
   https://vetnearme-content-api-production.up.railway.app
   ```

**Copy this URL - you'll need it!**

## Step 3: Test Your Deployment

### 3.1 Health Check

```bash
curl https://YOUR-RAILWAY-URL.up.railway.app/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "service": "VetNearMe Content API",
  "version": "1.0.0",
  "timestamp": "2025-11-01T..."
}
```

### 3.2 Stats Endpoint

```bash
curl https://YOUR-RAILWAY-URL.up.railway.app/stats
```

**Expected response:**
```json
{
  "total_content": 2,
  "total_decisions": 0,
  "reuse_rate": 0,
  "total_cost_saved": 0,
  "avg_similarity_score": 0,
  "timestamp": "2025-11-01T..."
}
```

### 3.3 Test Location Profile

```bash
curl -X POST 'https://YOUR-RAILWAY-URL.up.railway.app/location/profile' \
  -H 'Content-Type: application/json' \
  -d '{
    "city": "Tampa",
    "state": "FL",
    "lat": 27.9506,
    "lng": -82.4572
  }'
```

## Step 4: Update WordPress Settings

1. **Go to WordPress Admin**: https://vetnearme.ai/wp-admin
2. **Navigate to**: VNM Optimizer → Settings
3. **Update API Endpoint URL**:
   ```
   https://YOUR-RAILWAY-URL.up.railway.app
   ```
4. **Click "Save Changes"**
5. **Test Connection** - Should show "✓ Connected!"

## Step 5: Update Make.com (Optional)

Your Make.com scenario should continue working without changes because it calls the WordPress endpoint, which now calls your Railway API.

**No Make.com updates needed!** ✅

## Step 6: Database Persistence

**Important:** Railway's ephemeral filesystem means SQLite data might not persist between deployments.

### Option A: Use Railway's Persistent Volume (Recommended for SQLite)

1. **In Railway dashboard**, go to your service
2. **Click "Storage" tab** or "+ New" → "Volume"
3. **Add a volume**:
   - **Mount Path**: `/app/database`
   - **Size**: 1GB (free tier)
4. **Redeploy** your service

### Option B: Upgrade to PostgreSQL (Better for Production)

Railway offers PostgreSQL as a separate service:

1. **Click "+ New"** in your project
2. **Select "Database" → "PostgreSQL"**
3. **Railway provisions a database** (automatic)
4. **Update your code** to use PostgreSQL instead of SQLite (would require code changes)

**For now, Option A (Volume) is sufficient.**

## Step 7: Monitor Your Deployment

### View Logs

1. **Go to your service** in Railway
2. **Click "Deployments" tab**
3. **Click on active deployment**
4. **See real-time logs**

### Monitor Resource Usage

1. **Go to "Metrics" tab**
2. **See**:
   - CPU usage
   - Memory usage
   - Network traffic
   - Request count

### Set Up Alerts (Optional)

1. **Go to "Settings"**
2. **Configure deployment notifications** (email/Slack)

## Costs & Free Tier

**Railway Free Tier:**
- ✅ $5 usage credit per month
- ✅ 500 hours of runtime
- ✅ Enough for low-traffic APIs

**Your API usage estimate:**
- Always-on server: ~720 hours/month
- But with light traffic: Should stay under $5

**If you exceed free tier:**
- Railway charges $0.000231/GB-hour (RAM)
- ~$5-10/month for this API

## Troubleshooting

### Issue: Build Fails

**Error**: `Could not find requirements.txt`

**Solution**: Make sure requirements.txt is in root directory:
```bash
ls requirements.txt  # Should exist
```

### Issue: App Crashes on Start

**Check logs** for errors:
- Missing dependencies?
- Database connection issues?
- Port binding problems?

**Common fix**: Ensure start command uses `$PORT`:
```
uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

### Issue: Health Check Failing

Railway expects `/health` to return 200 status.

**Test locally**:
```bash
curl http://localhost:8080/health
```

**Fix**: Ensure health endpoint is working before deploying.

### Issue: Database Not Persisting

**Solution**: Add persistent volume (see Step 6)

## Automatic Deployments

Every time you push to GitHub `main` branch, Railway automatically:
1. ✅ Detects the push
2. ✅ Rebuilds the app
3. ✅ Runs tests (if configured)
4. ✅ Deploys new version
5. ✅ Zero-downtime deployment

**To deploy updates**:
```bash
git add .
git commit -m "Update API feature"
git push origin main
```

Railway does the rest!

## Security Best Practices

### 1. Environment Variables

✅ Never commit `.env` to GitHub
✅ Use Railway's Variables tab for secrets
✅ Rotate API keys regularly

### 2. CORS Configuration

Your API already has CORS configured for:
- https://vetnearme.ai
- https://make.com

**Add Railway domain** to allowed origins in `api/main.py`:
```python
allow_origins=[
    "https://vetnearme.ai",
    "https://make.com",
    "https://YOUR-RAILWAY-URL.up.railway.app"
]
```

### 3. Rate Limiting

Consider adding rate limiting for production:
- Prevent abuse
- Control costs
- Protect resources

## Next Steps After Deployment

1. ✅ **Test all endpoints** with production URL
2. ✅ **Update WordPress** settings
3. ✅ **Test Make.com scenario** end-to-end
4. ✅ **Monitor logs** for first 24 hours
5. ✅ **Set up PostgreSQL** if scaling up
6. ✅ **Configure Pinecone** for real vector search
7. ✅ **Add monitoring** (Sentry, LogDNA, etc.)

## Support & Resources

- **Railway Docs**: https://docs.railway.app
- **Railway Discord**: https://discord.gg/railway
- **FastAPI Docs**: https://fastapi.tiangolo.com

---

**Deployment Complete!**

Your API is now running on Railway with a permanent HTTPS URL.
