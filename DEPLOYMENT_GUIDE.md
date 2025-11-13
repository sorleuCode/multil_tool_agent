# 🚀 Deployment Guide - Advanced Multi-Tool Agent

## Quick Deploy to Hugging Face Spaces

### Option 1: One-Click Deploy (Recommended)
1. Visit: https://huggingface.co/spaces
2. Click "Create New Space"
3. Choose "Gradio" SDK
4. Upload all files from this project
5. Add your Space ID to the environment variables
6. Click "Deploy"!

### Option 2: GitHub Integration
1. Fork this project to your GitHub
2. Connect GitHub to Hugging Face Spaces
3. Auto-deploy on push

## Local Development Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Environment Variables (Optional)
```bash
# For local testing (not required)
export SPACE_HOST="your-local-host"
export SPACE_ID="your-username/your-space-name"
```

### Step 3: Run Locally
```bash
python main.py
```
Visit: http://localhost:7860

## File Structure for Deployment
```
your-hf-space/
├── main.py                    # Main application
├── advanced_agent.py          # Agent implementation
├── requirements.txt           # Dependencies
├── README.md                  # Documentation
├── PROJECT_SUMMARY.md         # Project overview
└── DEPLOYMENT_GUIDE.md        # This file
```

## Environment Variables

When running on Hugging Face Spaces, these are automatically set:
- `SPACE_HOST`: Your space hostname
- `SPACE_ID`: Your space identifier

For local development, these are optional.

## Testing Your Deployment

### 1. Basic Functionality Test
```python
from advanced_agent import AdvancedAgent
agent = AdvancedAgent()
print(agent("Calculate 15 + 27 * 3"))  # Should return: 96
```

### 2. Web Interface Test
- Navigate to your space URL
- Click "Login" to Hugging Face
- Click "Run Evaluation & Submit All Answers"
- Wait for results (takes several minutes)

## Troubleshooting

### Common Issues:

1. **Import Errors**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **Web Search Not Working**
   - Check internet connection
   - DuckDuckGo may have rate limits
   - Try different questions

3. **Space ID Issues**
   - Ensure your space is public for code verification
   - Check environment variables are set correctly

4. **Timeout Errors**
   - The evaluation takes 5-10 minutes for 20 questions
   - This is normal - be patient!

## Performance Optimization

### For Better Scores:
1. **Install all optional dependencies**:
   ```bash
   pip install PyPDF2 python-docx
   ```

2. **Test with diverse questions** before deployment

3. **Monitor the logs** during evaluation

4. **Check the leaderboard** after submission

## Success Indicators

✅ **Deployment Successful**:
- Gradio interface loads without errors
- Login button works
- Agent processes test questions
- Results display in table format

✅ **Evaluation Successful**:
- All 20 questions processed
- Score displayed (aim for 30%+)
- Results appear on leaderboard
- Code link is accessible

## Next Steps After Deployment

1. **Share your results** with the community
2. **Experiment with improvements** to the agent
3. **Compare performance** with other submissions
4. **Iterate and resubmit** for better scores

## Need Help?

- Check the **README.md** for detailed documentation
- Review **PROJECT_SUMMARY.md** for technical details
- Test the agent locally before deploying
- Join the Hugging Face community for support

---

**🎯 Ready to deploy your advanced multi-tool agent!**

Good luck with your GAIA benchmark evaluation! 🚀