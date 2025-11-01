# Loan Default Predictor 🏦

## Project Overview

This project is a machine learning model and **AI-powered web application** designed to predict the likelihood of a customer defaulting on a loan. The application provides not only predictions but also **natural language explanations** of loan decisions using AI (Google Gemini or local Ollama models).

### Key Features
* **AI-Powered Explanations** - Natural language explanations using Gemini 2.5 or local Ollama
* **Multiple View Modes** - AI, Simple, and Technical explanations for different audiences
* **SHAP Integration** - Waterfall plots showing feature importance
* **Secure Configuration** - API keys stored in `.env` files (never committed)
* **Privacy-Focused Option** - Local AI with Ollama (no data leaves your machine)
* **Smart Fallbacks** - Gemini → Ollama → Rule-based explanations

### Technologies Used
* **Machine Learning**: Scikit-learn, XGBoost, SHAP
* **AI/LLM**: Google Gemini API, Ollama (Llama 3.2)
* **Web Framework**: Streamlit
* **Data Analysis**: Pandas, NumPy, Seaborn, Matplotlib

## Quick Start

### 1. Clone and Install
```bash
git clone https://github.com/deinslejan/loan-default-predictor.git
cd loan-default-predictor
pip install -r requirements.txt
```

### 2. Set Up AI (Choose One or Both)

#### Option A: Google Gemini (Recommended - Free)
1. Get a free API key: https://makersuite.google.com/app/apikey
2. Create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
3. That's it! The app will use Gemini 2.5 for explanations

#### Option B: Ollama (Local, Private, Free)
1. Download Ollama: https://ollama.com/download
2. Install and pull a model:
   ```bash
   ollama pull llama3.2:3b
   ```
3. The app will automatically detect and use it

### 3. Run the Application
```bash
# Make sure to use the virtual environment's Streamlit
.\.venv\Scripts\streamlit run app.py
```

Open http://localhost:8501 in your browser!

## Project Structure

```
loan-default-predictor/
├── app.py                      # Main Streamlit application
├── data/
│   └── Loan_default.csv       # Dataset
├── models/
│   ├── model.pkl              # Trained model
│   ├── preprocessor.pkl       # Data preprocessor
│   ├── col_names.pkl          # Feature names
│   └── explainer.pkl          # SHAP explainer
├── notebooks/
│   └── 01_EDA_and_Modeling.ipynb  # Analysis and training
├── .env                       # API keys (not committed)
├── .env.example              # Template for .env
├── requirements.txt          # Python dependencies
├── AI_SETUP.md              # Detailed AI setup guide
├── OLLAMA_SETUP.md          # Ollama installation guide
├── QUICKSTART.md            # Quick start guide
└── README.md                # This file
```

## Features Demonstrated

### Machine Learning Skills
* **Exploratory Data Analysis (EDA)** - Comprehensive data analysis and visualization
* **Feature Engineering** - Creating meaningful features from raw data
* **Handling Imbalanced Data** - SMOTE and class weighting techniques
* **Model Selection** - Comparison of Logistic Regression and XGBoost
* **Model Evaluation** - Precision, Recall, F1-Score, ROC-AUC
* **Explainability** - SHAP values for model interpretability

### AI/LLM Integration Skills
* **Multi-Provider AI** - Integration with both cloud (Gemini) and local (Ollama) LLMs
* **Prompt Engineering** - Optimized prompts for financial explanations
* **Fallback Systems** - Graceful degradation from Gemini → Ollama → Rule-based
* **Environment Management** - Secure API key handling with python-dotenv

### Web Development Skills
* **Streamlit App** - Interactive, user-friendly web interface
* **Data Visualization** - SHAP plots, matplotlib integration
* **State Management** - Efficient handling of user inputs
* **Error Handling** - Robust error messages and fallbacks

## AI Explanation System

The app provides three levels of explanations:

1. **AI Explanation** (Default)
   - Powered by Google Gemini 2.5 or Ollama
   - Natural, conversational language
   - Personalized recommendations
   - Empathetic tone

2. **Simple Explanation**
   - Top 5 factors with plain language
   - Color-coded risk indicators
   - Quick, scannable format

3. **Technical View**
   - SHAP waterfall plot
   - Feature importance values
   - For data scientists and analysts

## Configuration

### AI Models

**Gemini** (Cloud-based):
- Models tried: `gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-flash-latest`
- Speed: ~1-2 seconds
- Quality: Excellent
- Cost: Free tier (15 requests/min)

**Ollama** (Local):
- Recommended model: `llama3.2:3b` (~5GB)
- Small model: `llama3.2:1b` (~1GB, less consistent)
- Speed: 5-10 seconds (first run), faster after
- Quality: Good (3b), Basic (1b)
- Cost: Free forever

### Environment Variables

Create a `.env` file:
```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

## Documentation

- **QUICKSTART.md** - Get started in 5 minutes
- **AI_SETUP.md** - Detailed AI configuration guide
- **OLLAMA_SETUP.md** - Local AI setup instructions
- **CHANGES.md** - Technical changelog

## Branch: ai-enhanced-explanations

This branch adds AI-powered explanations to the loan predictor. Key additions:
- Google Gemini API integration
- Ollama local LLM support
- Smart fallback system
- Customer-friendly explanation interface
- Security improvements (.env support)

## Future Enhancements

- [ ] Counterfactual explanations ("What if..." scenarios)
- [ ] Multi-language support
- [ ] Voice-based explanations
- [ ] Integration with customer chat support
- [ ] A/B testing of explanation quality
- [ ] Fine-tuned models for financial domain

## License

MIT License

## Acknowledgments

- Dataset: [Kaggle Loan Default Dataset]
- SHAP library for model explainability
- Google Gemini for AI explanations
- Ollama for local LLM support
- Streamlit for rapid web development