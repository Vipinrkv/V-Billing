# V-Billings Deployment Guide

## Overview

This guide covers deploying V-Billings to production environments.

## Deployment Options

### Option 1: Streamlit Cloud (Recommended)

#### Benefits

- ✅ Free hosting
- ✅ Easy deployment
- ✅ Automatic HTTPS
- ✅ Auto-scaling
- ✅ Custom domain support

#### Steps:

1. **Push to GitHub**

   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Create Streamlit Cloud Account**
   - Visit: https://streamlit.io/cloud
   - Sign up with GitHub account
   - Authorize Streamlit

3. **Deploy App**
   - Click "New app"
   - Select your GitHub repository
   - Select branch and file path (app.py)
   - Click "Deploy"

4. **Set Secrets**
   - Go to app settings
   - Update `.streamlit/secrets.toml`:

   ```toml
   [credentials]
   json = '{"type": "service_account", ...}'
   ```

5. **Configure Google Sheets**
   - Create API credentials
   - Add to secrets.toml
   - Share Google Sheet with service account email

#### Custom Domain

- Go to Settings in Streamlit Cloud
- Add custom domain
- Update DNS settings

### Option 2: Google Cloud Run

#### Benefits

- ✅ Scalable
- ✅ Secure
- ✅ Managed service
- ✅ Pay per use

#### Steps:

1. **Create Google Cloud Project**

   ```bash
   gcloud projects create billing-app
   gcloud config set project billing-app
   ```

2. **Enable Required APIs**

   ```bash
   gcloud services enable run.googleapis.com
   gcloud services enable sheets.googleapis.com
   gcloud services enable drive.googleapis.com
   ```

3. **Create Dockerfile**

   ```dockerfile
   FROM python:3.9-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install -r requirements.txt

   COPY . .

   CMD ["streamlit", "run", "app.py", "--server.port=8080"]
   ```

4. **Build and Deploy**

   ```bash
   gcloud builds submit --tag gcr.io/PROJECT_ID/billing-app
   gcloud run deploy billing-app \
     --image gcr.io/PROJECT_ID/billing-app \
     --platform managed \
     --region us-central1 \
     --memory 512Mi
   ```

5. **Set Environment Variables**
   ```bash
   gcloud run deploy billing-app \
     --update-env-vars \
     GOOGLE_APPLICATION_CREDENTIALS=/var/secrets/google/key.json
   ```

### Option 3: Heroku (Traditional)

#### Steps:

1. **Create Procfile**

   ```
   web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```

2. **Create runtime.txt**

   ```
   python-3.9.16
   ```

3. **Deploy**

   ```bash
   heroku login
   heroku create billing-app
   git push heroku main
   ```

4. **Set Config Vars**
   ```bash
   heroku config:set GOOGLE_APPLICATION_CREDENTIALS=...
   ```

### Option 4: AWS Lightsail

#### Steps:

1. Create Lightsail instance
2. SSH into instance
3. Install Python and dependencies
4. Clone repository
5. Set up systemd service
6. Configure Apache/Nginx reverse proxy
7. Set up SSL with Let's Encrypt

### Option 5: DigitalOcean App Platform

#### Steps:

1. Connect GitHub account
2. Select repository
3. Configure build settings
4. Set environment variables
5. Deploy

---

## Pre-Deployment Checklist

### Code Quality

- [ ] All functions documented
- [ ] Error handling complete
- [ ] No debug print statements
- [ ] No hardcoded credentials
- [ ] Constants defined properly

### Security

- [ ] Credentials in environment variables
- [ ] .gitignore configured
- [ ] No sensitive data in logs
- [ ] HTTPS enabled
- [ ] Session timeout configured
- [ ] Input validation on all forms
- [ ] SQL injection prevention (N/A - using API)
- [ ] CSRF protection enabled

### Testing

- [ ] All features tested
- [ ] User registration works
- [ ] Login/logout works
- [ ] Bill creation tested
- [ ] PDF generation works
- [ ] Filtering/search tested
- [ ] Edge cases handled
- [ ] Error messages user-friendly

### Performance

- [ ] Page load time acceptable
- [ ] No memory leaks
- [ ] Database queries optimized
- [ ] Images optimized
- [ ] CSS/JS minified

### Documentation

- [ ] README complete
- [ ] API credentials documented
- [ ] Deployment steps clear
- [ ] Troubleshooting guide provided
- [ ] Code comments present

---

## Environment Variables

### Required Variables

```bash
# Google API Credentials (JSON)
GOOGLE_APPLICATION_CREDENTIALS_JSON='{"type": "service_account", ...}'

# App Configuration
APP_NAME="V-Billings"
APP_ENVIRONMENT="production"

# Database
GOOGLE_SHEETS_NAME="V-Billings-DB"
```

### Optional Variables

```bash
# Server Configuration
SERVER_PORT=8501
SERVER_ADDRESS=0.0.0.0

# Logging
LOG_LEVEL="info"
LOG_FILE="app.log"
```

---

## Database Setup for Production

### 1. Create Master Google Sheet

```
File Name: V-Billings-DB-Prod
Worksheets:
  - Users
  - Bills
  - Audit Log (optional)
```

### 2. Share with Service Account

- Copy `client_email` from credentials.json
- Share Google Sheet with edit permissions
- Send link to service account email

### 3. Daily Backups

- Set up Google Sheets auto-backup
- Or use Google Drive backup feature
- Download backups to local storage

### 4. Audit Trail

Optional: Add audit logging

```python
def log_action(user_email, action, details):
    timestamp = datetime.now().isoformat()
    # Log to audit sheet
```

---

## Monitoring & Maintenance

### Health Checks

- Monitor app uptime
- Check error rates
- Track response times
- Monitor database connectivity

### Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Alerts

Set up alerts for:

- App crashes
- High error rates
- Slow response times
- Failed authentications

---

## Scaling Considerations

### Current Capacity

- Streamlit Cloud: Up to 10k daily active users
- Can handle 100k+ bills

### If You Need to Scale

1. **Database:** Consider PostgreSQL + Google Cloud SQL
2. **Cache:** Add Redis for session management
3. **CDN:** Use CloudFlare for static content
4. **Load Balancer:** Use Google Cloud Load Balancing

---

## Cost Estimation

### Streamlit Cloud

- Free tier or $7-100/month
- Google Sheets API: Free (up to 300 requests/min)

### Google Cloud Run

- $0.00001667 per vCPU-second
- Usually <$10/month for low traffic

### AWS

- Lightsail: $3.50-26/month
- RDS if needed: $10-50/month

### DigitalOcean

- Basic App: $5/month
- Standard App: $12/month

---

## Troubleshooting Deployment

### App Won't Start

- Check Python version compatibility
- Verify all dependencies installed
- Check environment variables
- Review deployment logs

### Database Connection Fails

- Verify credentials.json format
- Check service account email shared
- Verify API is enabled
- Check network access

### Slow Performance

- Check database query performance
- Reduce PDF generation time
- Cache frequently accessed data
- Optimize images

### Memory Issues

- Set memory limits
- Clear session data regularly
- Optimize data structures
- Use generators for large datasets

---

## Post-Deployment

### User Communication

1. Email announcement
2. Share login credentials
3. Provide support email
4. Create video tutorial

### Training

- Create user documentation
- Record screen cast tutorial
- Conduct live demo session
- Provide FAQ document

### Support

- Monitor error logs
- Response to user issues
- Track feature requests
- Plan improvements

---

## Updates & Maintenance

### Regular Updates

- Update Python dependencies
- Security patches
- Bug fixes
- Feature enhancements

### Process

1. Test in staging environment
2. Deploy to production
3. Monitor performance
4. Communicate with users

### Backup Strategy

- Automated Google Drive backups
- Weekly CSV exports
- Version control with Git
- Database snapshots

---

## Security Hardening

### Additional Measures

1. **Rate Limiting**

   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   ```

2. **Input Validation**
   - Use pydantic models
   - Sanitize all inputs
   - Validate file uploads

3. **Logging & Monitoring**
   - Log all authentications
   - Monitor API usage
   - Alert on suspicious activity

4. **HTTPS/SSL**
   - Auto-enabled on most platforms
   - Use strong certificates
   - Keep certs updated

5. **Data Encryption**
   - Encrypt at rest
   - Encrypt in transit
   - Secure key management

---

## Compliance

### GDPR Compliance

- User consent for data collection
- Right to be forgotten
- Data portability
- Privacy policy

### Data Protection

- Regular security audits
- Penetration testing
- Compliance certifications
- Data retention policies

---

## Production Runbook

### Daily Checks

- [ ] App is running
- [ ] No critical errors
- [ ] Database responding
- [ ] Performance normal

### Weekly Checks

- [ ] Review error logs
- [ ] Check resource usage
- [ ] Verify backups
- [ ] User satisfaction

### Monthly Checks

- [ ] Security updates
- [ ] Dependency updates
- [ ] Performance review
- [ ] Plan improvements

---

**Ready for production!** 🚀
