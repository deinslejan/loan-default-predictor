import streamlit as st
import pandas as pd
import pickle
import shap
import matplotlib.pyplot as plt 
import io
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# AI explanation imports
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

# === 1. Load Model, Preprocessor, and Column Names ===
try:
    with open('models/model.pkl', 'rb') as f_model:
        model = pickle.load(f_model)
    
    with open('models/preprocessor.pkl', 'rb') as f_preprocessor:
        preprocessor = pickle.load(f_preprocessor)
        
    with open('models/col_names.pkl', 'rb') as f_cols:
        col_names = pickle.load(f_cols)
        
    with open('models/explainer.pkl', 'rb') as f_explainer:  # <-- NEW: Load Explainer
        explainer = pickle.load(f_explainer)
        
    numerical_cols = col_names['num_cols']
    categorical_cols = col_names['cat_cols']
    
except FileNotFoundError:
    st.error("Error: Model or preprocessor files not found in 'models/' directory.")
    st.stop()
except Exception as e:
    st.error(f"An error occurred while loading files: {e}")
    st.stop()
    

# === 2. Set Up the Streamlit Page ===
st.set_page_config(
    page_title="Loan Default Predictor",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 Loan Default Risk Predictor & Explainer")
st.write("""
This app uses a Logistic Regression model to predict the probability of a customer
defaulting on a loan. Please enter the applicant's details on the left.
""")

# === AI Configuration ===
# Try to load API key from .env first
gemini_api_key = os.getenv('GEMINI_API_KEY')

# Show configuration info
with st.expander("⚙️ AI Explanation Settings", expanded=False):
    if gemini_api_key and gemini_api_key != 'your_api_key_here':
        st.success("✅ Gemini API key loaded from .env file!")
        st.info("💡 To change it, edit the `.env` file in the project root.")
    else:
        st.warning("⚠️ No Gemini API key found in .env file")
        st.write("""
        **To enable Gemini AI:**
        1. Create a `.env` file in the project root (copy from `.env.example`)
        2. Get a free API key: https://makersuite.google.com/app/apikey
        3. Add it to `.env`: `GEMINI_API_KEY=your_key_here`
        4. Restart the app
        """)
        
        # Option to override with manual input
        manual_key = st.text_input(
            "Or enter API key temporarily (not recommended for production)",
            type="password",
            help="This will only work for this session"
        )
        if manual_key:
            gemini_api_key = manual_key
            st.success("✅ Temporary API key set!")
    
    # Show AI status
    st.divider()
    st.write("**AI Systems Status:**")
    
    # Debug info (without exposing sensitive data)
    with st.expander("🔍 Debug Info", expanded=False):
        st.code(f"""
API Key loaded: {bool(gemini_api_key)}
API Key valid: {bool(gemini_api_key and gemini_api_key != 'your_api_key_here')}
GEMINI_AVAILABLE: {GEMINI_AVAILABLE}
OLLAMA_AVAILABLE: {OLLAMA_AVAILABLE}
        """)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if gemini_api_key and gemini_api_key != 'your_api_key_here' and GEMINI_AVAILABLE:
            st.success("🌟 Gemini: Ready")
        else:
            st.error("🌟 Gemini: Not configured")
    with col2:
        if OLLAMA_AVAILABLE:
            st.success("🦙 Ollama: Available")
            st.caption("💡 Using llama3.2:1b (small). For better quality, upgrade to llama3.2:3b")
        else:
            st.warning("🦙 Ollama: Not installed")
    with col3:
        st.info("📋 Rule-based: Always available")


# === 3. Get User Input (Sidebar) ===
st.sidebar.header("Applicant Information")
col1, col2 = st.sidebar.columns(2)
with col1:
    Income = st.number_input("Annual Income", min_value=10000, max_value=1000000, value=50000, step=1000)
    Age = st.number_input("Age", min_value=18, max_value=70, value=30, step=1)
    CreditScore = st.number_input("Credit Score", min_value=300, max_value=850, value=650, step=1)
    MonthsEmployed = st.number_input("Months Employed", min_value=0, max_value=120, value=36, step=1)
with col2:
    LoanAmount = st.number_input("Loan Amount", min_value=1000, max_value=250000, value=10000, step=500)
    InterestRate = st.number_input("Interest Rate (%)", min_value=2.0, max_value=25.0, value=10.0, step=0.1)
    DTIRatio = st.number_input("Debt-to-Income Ratio (DTI)", min_value=0.1, max_value=0.9, value=0.3, step=0.01)
    NumCreditLines = st.number_input("Number of Credit Lines", min_value=0, max_value=20, value=5, step=1)
st.sidebar.subheader("Other Details")
Education = st.sidebar.selectbox("Education Level", ('High School', 'Bachelor\'s', 'Master\'s', 'PhD'))
EmploymentType = st.sidebar.selectbox("Employment Type", ('Full-time', 'Part-time', 'Self-employed', 'Unemployed'))
MaritalStatus = st.sidebar.selectbox("Marital Status", ('Single', 'Married', 'Divorced'))
LoanPurpose = st.sidebar.selectbox("Loan Purpose", ('Auto', 'Business', 'Education', 'Home', 'Other'))
LoanTerm = st.sidebar.selectbox("Loan Term (Months)", (12, 24, 36, 48, 60))
HasMortgage = st.sidebar.radio("Has Mortgage?", ("Yes", "No"))
HasDependents = st.sidebar.radio("Has Dependents?", ("Yes", "No"))
HasCoSigner = st.sidebar.radio("Has Co-Signer?", ("Yes", "No"))


# === NEW: 4. Helper Functions ===
def st_shap(buffer):
    """Renders a plot from a BytesIO buffer."""
    st.image(buffer, use_container_width=True)

def get_feature_explanation(feature_name, feature_value, shap_value, is_increasing_risk):
    """Converts technical feature names and SHAP values into customer-friendly explanations."""
    
    # Feature name mappings
    feature_map = {
        'num__Age': 'Your age',
        'num__Income': 'Your annual income',
        'num__LoanAmount': 'The loan amount you requested',
        'num__CreditScore': 'Your credit score',
        'num__MonthsEmployed': 'Your employment duration',
        'num__NumCreditLines': 'Your number of credit lines',
        'num__InterestRate': 'The interest rate',
        'num__DTIRatio': 'Your debt-to-income ratio',
        'cat__Education_High School': 'Having a high school education',
        'cat__Education_Bachelor\'s': 'Having a bachelor\'s degree',
        'cat__Education_Master\'s': 'Having a master\'s degree',
        'cat__Education_PhD': 'Having a PhD',
        'cat__EmploymentType_Full-time': 'Being employed full-time',
        'cat__EmploymentType_Part-time': 'Being employed part-time',
        'cat__EmploymentType_Self-employed': 'Being self-employed',
        'cat__EmploymentType_Unemployed': 'Being unemployed',
        'cat__MaritalStatus_Single': 'Being single',
        'cat__MaritalStatus_Married': 'Being married',
        'cat__MaritalStatus_Divorced': 'Being divorced',
        'cat__HasMortgage_Yes': 'Having a mortgage',
        'cat__HasMortgage_No': 'Not having a mortgage',
        'cat__HasDependents_Yes': 'Having dependents',
        'cat__HasDependents_No': 'Not having dependents',
        'cat__HasCoSigner_Yes': 'Having a co-signer',
        'cat__HasCoSigner_No': 'Not having a co-signer',
        'cat__LoanPurpose_Auto': 'Loan purpose: Auto',
        'cat__LoanPurpose_Business': 'Loan purpose: Business',
        'cat__LoanPurpose_Education': 'Loan purpose: Education',
        'cat__LoanPurpose_Home': 'Loan purpose: Home',
        'cat__LoanPurpose_Other': 'Loan purpose: Other',
    }
    
    # Get friendly name
    friendly_name = feature_map.get(feature_name, feature_name.replace('num__', '').replace('cat__', '').replace('_', ' '))
    
    # Create explanation based on feature type and impact
    impact_strength = abs(shap_value)
    direction = "increases" if is_increasing_risk else "reduces"
    
    # Contextual explanations
    if 'Age' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} ({feature_value:.0f} years) is relatively young, which slightly increases the risk assessment."
        else:
            explanation = f"{friendly_name} ({feature_value:.0f} years) shows maturity, which helps reduce the risk."
    
    elif 'Income' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} (${feature_value:,.0f}) is on the lower side, which increases the perceived risk."
        else:
            explanation = f"{friendly_name} (${feature_value:,.0f}) is strong, which significantly reduces your risk profile."
    
    elif 'LoanAmount' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} (${feature_value:,.0f}) is relatively high, which increases the risk."
        else:
            explanation = f"{friendly_name} (${feature_value:,.0f}) is moderate and manageable, reducing the risk."
    
    elif 'CreditScore' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} ({feature_value:.0f}) could be higher, which affects the risk assessment."
        else:
            explanation = f"{friendly_name} ({feature_value:.0f}) is good, which helps lower your risk."
    
    elif 'MonthsEmployed' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} ({feature_value:.0f} months) shows limited job stability, increasing risk."
        else:
            explanation = f"{friendly_name} ({feature_value:.0f} months) demonstrates job stability, reducing risk."
    
    elif 'NumCreditLines' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} ({feature_value:.0f}) suggests you may be overextended, increasing risk."
        else:
            explanation = f"{friendly_name} ({feature_value:.0f}) is at a healthy level, reducing risk."
    
    elif 'InterestRate' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} ({feature_value:.1f}%) is higher, which increases repayment burden and risk."
        else:
            explanation = f"{friendly_name} ({feature_value:.1f}%) is favorable, making repayment more manageable."
    
    elif 'DTIRatio' in feature_name:
        if is_increasing_risk:
            explanation = f"{friendly_name} ({feature_value:.1%}) shows significant existing debt, increasing risk."
        else:
            explanation = f"{friendly_name} ({feature_value:.1%}) is low, showing you can comfortably handle payments."
    
    elif 'Full-time' in feature_name and feature_value == 1:
        explanation = f"{friendly_name} provides stable income, which {direction} your risk."
    
    elif 'HasDependents' in feature_name:
        if 'Yes' in feature_name and feature_value == 1:
            explanation = "Having dependents increases financial responsibilities, slightly raising the risk."
        else:
            explanation = "Not having dependents means fewer financial obligations, reducing risk."
    
    elif 'HasCoSigner' in feature_name:
        if 'Yes' in feature_name and feature_value == 1:
            explanation = "Having a co-signer provides additional security, significantly reducing risk."
        else:
            explanation = "Not having a co-signer means you bear full responsibility, which increases risk."
    
    elif 'Education' in feature_name and feature_value == 1:
        explanation = f"{friendly_name} {direction} your risk profile based on typical income potential."
    
    else:
        # Generic explanation
        explanation = f"{friendly_name} {direction} your default risk."
    
    return explanation

def generate_ai_explanation(input_data, prediction_prob, prediction, shap_explanation, gemini_api_key=None):
    """
    Generate AI-powered explanation using Gemini (primary) or Ollama (fallback).
    """
    
    # Prepare data for AI
    top_features = []
    shap_vals = shap_explanation.values
    feature_vals = shap_explanation.data
    feature_names_list = shap_explanation.feature_names
    
    # Get top 5 features
    feature_importance = [(abs(shap_vals[i]), i) for i in range(len(shap_vals))]
    feature_importance.sort(reverse=True)
    
    for _, idx in feature_importance[:5]:
        feat_name = feature_names_list[idx]
        feat_val = feature_vals[idx]
        shap_val = shap_vals[idx]
        direction = "increases risk" if shap_val > 0 else "decreases risk"
        top_features.append(f"- {feat_name} = {feat_val:.2f} (SHAP: {shap_val:.3f}, {direction})")
    
    # Create prompt
    risk_level = "HIGH" if prediction == 1 else "LOW"
    
    # Simpler, more direct prompt for smaller models
    simple_prompt = f"""Explain this loan decision in friendly language:

Risk Level: {risk_level} ({prediction_prob*100:.1f}% default probability)
Age: {input_data['Age'][0]}, Income: ${input_data['Income'][0]:,}, Credit Score: {input_data['CreditScore'][0]}
Loan Amount: ${input_data['LoanAmount'][0]:,}, Employment: {input_data['MonthsEmployed'][0]} months

Write 3 paragraphs:
1. Why this decision was made (focus on the key factors)
2. Three specific tips to improve loan prospects
3. Encouraging closing statement

Keep it under 200 words, friendly tone, use "you/your"."""

    # Full detailed prompt for better models
    full_prompt = f"""You are a friendly loan officer explaining a loan decision to a customer in simple, empathetic language.

Loan Decision: {risk_level} RISK ({prediction_prob*100:.1f}% probability of default)

Customer Profile:
- Age: {input_data['Age'][0]} years
- Income: ${input_data['Income'][0]:,}
- Loan Amount: ${input_data['LoanAmount'][0]:,}
- Credit Score: {input_data['CreditScore'][0]}
- Employment: {input_data['EmploymentType'][0]} for {input_data['MonthsEmployed'][0]} months
- Debt-to-Income Ratio: {input_data['DTIRatio'][0]:.1%}

Top factors affecting this decision:
{chr(10).join(top_features)}

Please provide:
1. A brief, friendly explanation of why this decision was made (2-3 sentences)
2. 3 specific, actionable recommendations for the customer to improve their loan prospects
3. An encouraging closing statement

Keep it conversational, empathetic, and avoid technical jargon. Use "you/your" to address the customer directly."""

    # Try Gemini first
    if gemini_api_key and gemini_api_key != 'your_api_key_here' and GEMINI_AVAILABLE:
        try:
            genai.configure(api_key=gemini_api_key)
            
            # Use the latest available models (based on your account)
            model_names = ['gemini-2.5-flash', 'gemini-2.0-flash', 'gemini-flash-latest', 'gemini-pro-latest']
            
            for model_name in model_names:
                try:
                    model = genai.GenerativeModel(model_name)
                    response = model.generate_content(full_prompt)
                    return response.text, "gemini"
                except Exception as model_error:
                    continue  # Try next model
            
            # If all models failed, raise the last error
            raise Exception(f"No compatible Gemini models found. Tried: {', '.join(model_names)}")
            
        except Exception as e:
            st.warning(f"Gemini API failed: {str(e)}. Trying Ollama...")
    
    # Fallback to Ollama
    if OLLAMA_AVAILABLE:
        try:
            response = ollama.chat(
                model='llama3.2:1b',
                messages=[
                    {'role': 'system', 'content': 'You are a helpful financial advisor. Always provide practical advice. Never refuse to help or mention policies. Just give the requested explanation directly.'},
                    {'role': 'user', 'content': simple_prompt}
                ],
                options={
                    'temperature': 0.7,
                    'num_predict': 300
                }
            )
            return response['message']['content'], "ollama"
        except Exception as e:
            st.warning(f"Ollama failed: {str(e)}. Using rule-based explanation.")
    
    # Fallback to rule-based
    if prediction == 1:
        fallback = f"""Based on your application, we've identified a higher risk of default ({prediction_prob*100:.1f}% probability).

**Key Concerns:**
The main factors affecting this assessment are your current financial profile, particularly regarding income relative to the loan amount and your credit history.

**What You Can Do:**
1. **Improve your credit score** - Pay down existing debts and ensure all bills are paid on time
2. **Increase your income** or consider a smaller loan amount to improve your debt-to-income ratio
3. **Add a co-signer** with strong credit to significantly improve your approval chances

**Next Steps:**
Don't be discouraged! Many customers improve their financial profile and successfully obtain loans. Consider working with a financial advisor to strengthen your application."""
    else:
        fallback = f"""Great news! Your application shows a low risk profile ({prediction_prob*100:.1f}% default probability).

**Why This Decision:**
Your strong financial foundation - including stable employment, good credit history, and healthy debt-to-income ratio - indicates you're well-positioned to manage this loan responsibly.

**Recommendations:**
1. **Maintain your credit score** by continuing to pay bills on time
2. **Keep your debt-to-income ratio stable** - avoid taking on additional significant debts
3. **Continue building your emergency fund** to ensure you can handle unexpected expenses

**Moving Forward:**
You're in a strong position! Maintaining these positive financial habits will continue to serve you well."""
    
    return fallback, "rule-based"

@st.cache_data
def get_shap_plot(_explainer, _features_processed, _feature_names):
    """Generates a SHAP waterfall plot showing top features."""
    
    shap_values = _explainer.shap_values(_features_processed)
    shap_values_for_one_sample = shap_values[0] 
    expected_value = _explainer.expected_value
    
    # Create a SHAP Explanation object for the waterfall plot
    explanation = shap.Explanation(
        values=shap_values_for_one_sample,
        base_values=expected_value,
        data=_features_processed.values[0],
        feature_names=_feature_names
    )
    
    # Create waterfall plot (shows top features more clearly)
    fig, ax = plt.subplots(figsize=(10, 8))
    shap.waterfall_plot(explanation, max_display=10, show=False)
    
    # Save the plot to an in-memory buffer
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches='tight', dpi=120)
    buf.seek(0)
    
    plt.close(fig)
    return buf, explanation


# === 5. Prediction Logic === (Was step 4)
if st.sidebar.button("Predict Loan Default Risk", type="primary"):
    
    # --- A. Create DataFrame from inputs ---
    input_data = {
        'Age': [Age], 'Income': [Income], 'LoanAmount': [LoanAmount], 
        'CreditScore': [CreditScore], 'MonthsEmployed': [MonthsEmployed],
        'NumCreditLines': [NumCreditLines], 'InterestRate': [InterestRate],
        'DTIRatio': [DTIRatio], 'Education': [Education], 
        'EmploymentType': [EmploymentType], 'MaritalStatus': [MaritalStatus],
        'HasMortgage': [HasMortgage], 'HasDependents': [HasDependents],
        'LoanPurpose': [LoanPurpose], 'HasCoSigner': [HasCoSigner],
        'LoanTerm': [LoanTerm]
    }
    input_df = pd.DataFrame(input_data)

    # --- B. Preprocess the input data ---
    try:
        # Get the feature names *after* one-hot encoding
        feature_names = preprocessor.get_feature_names_out()
        input_processed = preprocessor.transform(input_df)
        
        # --- C. Make Prediction ---
        prediction_prob = model.predict_proba(input_processed)[0][1] # Get probability of default
        prediction = model.predict(input_processed)[0] # Get 0 or 1
        
        # --- D. Display the Result ---
        st.subheader("Prediction Result")
        
        if prediction == 1:
            st.error(f"High Risk: {prediction_prob*100:.2f}% Probability of Default")
            st.warning("""
            **Recommendation:** This application is flagged for high default risk.
            Further manual review is strongly recommended.
            """)
        else:
            st.success(f"Low Risk: {prediction_prob*100:.2f}% Probability of Default")
            st.info("""
            **Recommendation:** This application appears to be low risk.
            """)
        
        # --- E. Display SHAP Explanation ---
        st.subheader("Why did the model make this decision?")
        
        # Convert the processed sparse matrix to a dense DataFrame for SHAP
        input_processed_df = pd.DataFrame(input_processed, columns=feature_names)
        
        # Generate and display the plot
        shap_plot_buffer, shap_explanation = get_shap_plot(explainer, input_processed_df, feature_names)
        
        # Create three tabs for different explanation types
        tab1, tab2, tab3 = st.tabs(["🤖 AI Explanation", "📊 Simple Explanation", "🔬 Technical View"])
        
        with tab1:
            st.write("### AI-Powered Personalized Explanation")
            
            with st.spinner("Generating personalized explanation..."):
                ai_explanation, source = generate_ai_explanation(
                    input_data, 
                    prediction_prob, 
                    prediction, 
                    shap_explanation,
                    gemini_api_key
                )
            
            # Show which AI was used
            if source == "gemini":
                st.caption("🌟 Powered by Google Gemini AI")
            elif source == "ollama":
                st.caption("🦙 Powered by Ollama (Local AI)")
            else:
                st.caption("📋 Rule-based explanation")
            
            # Display the AI explanation
            st.markdown(ai_explanation)
            
            # Add a feedback section
            st.divider()
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("Helpful"):
                    st.success("Thank you for your feedback!")
            with col2:
                if st.button("Not helpful"):
                    st.info("We'll work on improving our explanations!")
            with col3:
                if st.button("Need clarification"):
                    st.info("Please contact our support team for personalized assistance.")
        
        with tab2:
            st.write("### What This Means For You")
            st.write("Here are the main factors that influenced your loan assessment:")
            
            # Get top features and their SHAP values
            shap_vals = shap_explanation.values
            feature_vals = shap_explanation.data
            feature_names_list = shap_explanation.feature_names
            
            # Sort by absolute SHAP value to get most important features
            feature_importance = [(abs(shap_vals[i]), i) for i in range(len(shap_vals))]
            feature_importance.sort(reverse=True)
            
            # Display top 5 in customer-friendly language
            st.write("**Top 5 Factors:**")
            for rank, (importance, idx) in enumerate(feature_importance[:5], 1):
                feat_name = feature_names_list[idx]
                feat_val = feature_vals[idx]
                shap_val = shap_vals[idx]
                is_increasing = shap_val > 0
                
                # Get friendly explanation
                explanation = get_feature_explanation(feat_name, feat_val, shap_val, is_increasing)
                
                # Display with color coding
                if is_increasing:
                    st.markdown(f"**{rank}.** 🔴 {explanation}")
                else:
                    st.markdown(f"**{rank}.** 🔵 {explanation}")
            
            st.info("💡 **Tip:** Red items increase risk, blue items decrease risk. Focus on improving the red factors to get better loan terms!")
        
        with tab3:
            st.write("""
            This waterfall plot shows the **top 10 features** that most influenced the prediction.
            Features pushing towards **higher risk** are shown in red, while features pushing 
            towards **lower risk** are shown in blue.
            """)
            st_shap(shap_plot_buffer)

            
    except Exception as e:
        st.error(f"An error occurred during prediction: {e}")