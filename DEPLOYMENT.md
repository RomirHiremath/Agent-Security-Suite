# Vercel Deployment Guide for AgenticSentryKit

This guide will help you deploy AgenticSentryKit to Vercel as a serverless application.

## 🚀 Quick Deployment

### Prerequisites
- Vercel account (free tier available)
- Git repository with your code
- Vercel CLI (optional, for local testing)

### Method 1: Deploy via Vercel Dashboard

1. **Push your code to GitHub/GitLab/Bitbucket**
   ```bash
   git add .
   git commit -m "Add Vercel deployment configuration"
   git push origin main
   ```

2. **Import project in Vercel**
   - Go to [vercel.com](https://vercel.com)
   - Click "New Project"
   - Import your repository
   - Vercel will auto-detect the Python configuration

3. **Configure environment variables** (optional)
   - In Vercel dashboard, go to Project Settings → Environment Variables
   - Add any required environment variables from `env.example`

4. **Deploy**
   - Click "Deploy"
   - Your app will be available at `https://your-project.vercel.app`

### Method 2: Deploy via Vercel CLI

1. **Install Vercel CLI**
   ```bash
   npm i -g vercel
   ```

2. **Login to Vercel**
   ```bash
   vercel login
   ```

3. **Deploy from project directory**
   ```bash
   cd /path/to/AgenticSentryKit-2
   vercel
   ```

4. **Follow the prompts**
   - Link to existing project or create new one
   - Configure settings as needed

## 🔧 Configuration Details

### Vercel Configuration (`vercel.json`)
- **Builds**: Uses `@vercel/python` for Python serverless functions
- **Routes**: Routes all requests to the Flask app
- **Static Files**: Serves static files from `/web_ui/static/`
- **Timeout**: 30 seconds max duration for functions

### Dependencies (`requirements.txt`)
- Core AgenticSentryKit dependencies
- Flask and web framework dependencies
- Optional framework adapters (OpenAI, LangChain, etc.)

### Serverless Function (`api/index.py`)
- Entry point for Vercel serverless functions
- Imports and wraps the Flask application
- Handles WSGI interface for serverless environment

## 🌐 Environment Variables

Configure these in Vercel dashboard under Project Settings → Environment Variables:

### Required
- `FLASK_ENV=production`
- `SECRET_KEY=your-secret-key-here`

### Optional
- `DEFAULT_POLICY_PATH=policy.yaml`
- `OTEL_EXPORTER_OTLP_ENDPOINT=your-otel-endpoint`
- `OPENAI_API_KEY=your-openai-key` (for OpenAI adapter)
- `LANGCHAIN_API_KEY=your-langchain-key` (for LangChain adapter)

## 📊 Features Available on Vercel

### ✅ Working Features
- **Web Interface**: Full Flask web UI
- **Security Analysis**: All 5 security checks
- **File Upload**: JSON file processing
- **Examples**: Pre-built security scenarios
- **Reports**: HTML, JSON, SARIF, JUnit formats
- **CLI Integration**: Command-line interface
- **Framework Adapters**: All 5 major AI frameworks

### ⚠️ Limitations
- **File Storage**: Temporary files only (serverless)
- **Persistent Storage**: Use external services (S3, etc.)
- **Long-running Tasks**: 30-second timeout limit
- **WebSockets**: Not supported in serverless functions

## 🔍 Testing Your Deployment

1. **Access your deployed app**
   ```
   https://your-project.vercel.app
   ```

2. **Test core functionality**
   - Navigate to Examples page
   - Try "Goal Drift Example"
   - Click "Try This Example"
   - Run security analysis

3. **Verify all features**
   - Dashboard loads correctly
   - Examples page works
   - Analysis form functions
   - Results display properly
   - Reports download successfully

## 🛠️ Troubleshooting

### Common Issues

**Import Errors**
- Ensure all dependencies are in `requirements.txt`
- Check Python path configuration in `api/index.py`

**Static Files Not Loading**
- Verify `vercel.json` routes configuration
- Check file paths in templates

**Function Timeout**
- Optimize code for faster execution
- Consider breaking large operations into smaller chunks

**Environment Variables**
- Ensure all required env vars are set in Vercel dashboard
- Check variable names match exactly

### Debug Mode
For debugging, you can temporarily set:
```bash
FLASK_ENV=development
FLASK_DEBUG=True
```

## 📈 Scaling Considerations

### Performance
- Vercel automatically scales serverless functions
- Cold starts may add latency (typically <1 second)
- Consider caching for frequently accessed data

### Cost Optimization
- Free tier: 100GB bandwidth, 1000 serverless function executions
- Pro tier: $20/month for higher limits
- Monitor usage in Vercel dashboard

### Monitoring
- Use Vercel Analytics for performance insights
- Integrate with external monitoring (DataDog, New Relic)
- Set up alerts for function errors

## 🔐 Security Best Practices

1. **Environment Variables**
   - Never commit secrets to repository
   - Use Vercel's environment variable system
   - Rotate keys regularly

2. **HTTPS**
   - Vercel provides free SSL certificates
   - All traffic is encrypted by default

3. **Access Control**
   - Consider adding authentication for production use
   - Implement rate limiting if needed

## 🎯 Production Deployment Checklist

- [ ] Code pushed to Git repository
- [ ] Environment variables configured
- [ ] Domain configured (optional)
- [ ] SSL certificate active
- [ ] Monitoring set up
- [ ] Error tracking configured
- [ ] Performance monitoring enabled
- [ ] Backup strategy in place

## 📞 Support

- **Vercel Documentation**: [vercel.com/docs](https://vercel.com/docs)
- **AgenticSentryKit Issues**: Create GitHub issue
- **Community**: Join discussions in project repository

---

**Your AgenticSentryKit is now ready for production deployment on Vercel!** 🚀
