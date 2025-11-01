# AI-Enhanced Explanations Setup Guide

This branch adds AI-powered explanations to make loan decisions more understandable for customers.

## Features

- 🤖 **AI-Powered Explanations**: Natural, conversational explanations of loan decisions
- 🎯 **Smart Fallback**: Tries Gemini → Ollama → Rule-based explanations
- 💬 **Customer-Friendly**: Translates technical SHAP values into plain language
- 🎨 **Three View Modes**: AI, Simple, and Technical explanations

## Setup Options

### Option 1: Google Gemini (Recommended - FREE)

1. Get a free API key from: https://makersuite.google.com/app/apikey
2. In the app, expand "⚙️ AI Explanation Settings"
3. Enter your API key
4. Done! You'll get high-quality AI explanations

**Pros:**
- ✅ Free tier (15 requests/minute)
- ✅ High quality explanations
- ✅ No local installation needed

### Option 2: Ollama (Local AI - FREE)

1. Install Ollama: https://ollama.com
2. Pull a small model:
   ```bash
   ollama pull llama3.2:1b
   ```
3. Run the app - it will automatically use Ollama if no Gemini key is provided

**Pros:**
- ✅ Completely free
- ✅ Runs offline
- ✅ Privacy-focused (data never leaves your machine)

**Cons:**
- ⚠️ Requires ~2GB disk space
- ⚠️ Slightly slower than Gemini

### Option 3: Rule-Based (Fallback)

If neither Gemini nor Ollama is available, the app automatically uses smart rule-based explanations.

## How It Works

```
User makes prediction
    ↓
Try Gemini (if API key provided)
    ↓ (if fails)
Try Ollama (if installed)
    ↓ (if fails)
Use Rule-Based Explanation
```

## Example Output

**AI Explanation:**
> Based on your application, we've identified a few areas that led to this assessment. Your income of $50,000 is solid, which is great! However, with a loan amount of $10,000 and your current credit score of 650, there's a slightly elevated risk. Don't worry though - here's what you can do:
>
> 1. **Build your credit score** - Even a 50-point increase could significantly improve your terms
> 2. **Consider a co-signer** - This can reduce your interest rate by 2-3%
> 3. **Reduce your debt-to-income ratio** - Try to pay down other debts before applying
>
> You're on the right track! These small improvements can make a big difference.

## Installation

```bash
pip install -r requirements.txt
```

## Running the App

```bash
streamlit run app.py
```

## Troubleshooting

**"Gemini API failed"**
- Check your API key is correct
- Verify you haven't exceeded rate limits (15 requests/minute free tier)
- The app will automatically fallback to Ollama or rule-based

**"Ollama failed"**
- Make sure Ollama is running: `ollama serve`
- Verify you have the model: `ollama list`
- Pull the model if needed: `ollama pull llama3.2:1b`

**AI explanations are slow**
- Gemini: Usually fast (1-2 seconds)
- Ollama: Can take 5-10 seconds on first run, faster after
- Consider upgrading Ollama model size for better quality

## Cost Comparison

| Option | Cost | Quality | Speed | Privacy |
|--------|------|---------|-------|---------|
| Gemini | Free (15 req/min) | Excellent | Fast | API call |
| Ollama | Free | Good | Medium | Local |
| Rule-based | Free | Basic | Instant | Local |

## Future Enhancements

- [ ] Add counterfactual explanations ("What if...")
- [ ] Multi-language support
- [ ] Voice-based explanations
- [ ] Integration with customer chat support
