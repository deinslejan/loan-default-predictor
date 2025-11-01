# Quick Start Guide - AI-Enhanced Loan Predictor

## What's New? 🎉
This branch adds **AI-powered explanations** that translate technical loan decisions into plain English!

## Setup (5 minutes)

### Step 1: Get a Free Gemini API Key
1. Visit: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key

### Step 2: Configure the .env File
1. Open the `.env` file in the project root
2. Replace `your_api_key_here` with your actual API key:
   ```
   GEMINI_API_KEY=AIzaSy...your_actual_key...
   ```
3. Save the file

### Step 3: Restart the App
```powershell
streamlit run app.py
```

## That's It! ✅

The app will now:
- ✅ Load your API key from `.env` (secure!)
- ✅ Show "Gemini API key loaded from .env file!"
- ✅ Generate AI explanations when you make predictions

## Testing the AI Explanation

1. Open http://localhost:8502
2. Fill in loan applicant details
3. Click "Predict Loan Default Risk"
4. Go to the **🤖 AI Explanation** tab
5. You should see personalized, conversational explanations!

## What if it doesn't work?

### Check the AI Status
- Expand "⚙️ AI Explanation Settings" at the top
- You should see:
  - 🌟 Gemini: Ready ✅
  - 🦙 Ollama: Not installed (that's OK!)
  - 📋 Rule-based: Always available ✅

### Common Issues

**"Gemini API failed: Invalid API key"**
- Double-check your API key in `.env`
- Make sure there are no extra spaces
- Verify the key is active at https://makersuite.google.com

**"Rule-based explanation" appears instead of AI**
- Check if `.env` file exists in project root
- Verify `GEMINI_API_KEY` is set correctly
- Restart the Streamlit app after changing `.env`

**Rate limit exceeded**
- Free tier: 15 requests/minute
- Wait a minute and try again
- Or install Ollama for unlimited local AI (see OLLAMA_SETUP.md)

## Want Local AI Instead? (Optional)

See `OLLAMA_SETUP.md` for instructions to install Ollama.
- ✅ Completely free forever
- ✅ Works offline
- ✅ No rate limits
- ✅ Privacy-focused (data never leaves your machine)

## Example Output

**With AI (Gemini):**
> Great news! Your application shows a low risk profile (42.5% default probability).
> 
> Your strong financial foundation - including stable full-time employment for 36 months, 
> a solid income of $50,000, and a healthy debt-to-income ratio of 30% - indicates you're 
> well-positioned to manage this loan responsibly.
>
> **Recommendations:**
> 1. Maintain your credit score by continuing to pay bills on time
> 2. Keep your debt-to-income ratio stable - avoid taking on additional significant debts
> 3. Continue building your emergency fund to ensure you can handle unexpected expenses
>
> You're in a strong position! Maintaining these positive financial habits will continue to serve you well.

**Without AI (Rule-based):**
> Great news! Your application shows a low risk profile (42.5% probability of default).
> 
> **Why This Decision:**
> Your strong financial foundation - including stable employment, good credit history, and healthy 
> debt-to-income ratio - indicates you're well-positioned to manage this loan responsibly.
> 
> [Structured bullet points follow...]

## Files to Know About

- `.env` - Your API keys (NEVER commit this!)
- `.env.example` - Template for .env file (safe to commit)
- `OLLAMA_SETUP.md` - How to install local AI
- `AI_SETUP.md` - Detailed AI configuration guide
- `CHANGES.md` - Technical changes in this branch

## Security Note 🔒

The `.env` file is automatically ignored by git (see `.gitignore`).
Your API keys will **never** be committed to the repository!

## Questions?

Check the documentation:
- Basic setup: This file (QUICKSTART.md)
- AI configuration: AI_SETUP.md  
- Ollama installation: OLLAMA_SETUP.md
- Technical details: CHANGES.md
