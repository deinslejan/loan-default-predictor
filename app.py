import streamlit as st
import pandas as pd
import pickle

# === 1. Load Model, Preprocessor, and Column Names ===
try:
    with open('models/model.pkl', 'rb') as f_model:
        model = pickle.load(f_model)
    
    with open('models/preprocessor.pkl', 'rb') as f_preprocessor:
        preprocessor = pickle.load(f_preprocessor)
        
    with open('models/col_names.pkl', 'rb') as f_cols:
        col_names = pickle.load(f_cols)
        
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

st.title("🏦 Loan Default Risk Predictor")
st.write("""
This app uses a Logistic Regression model to predict the probability of a customer
defaulting on a loan. Please enter the applicant's details on the left.
""")

# === 3. Get User Input (Sidebar) ===
st.sidebar.header("Applicant Information")

# Create two columns for a cleaner layout
col1, col2 = st.sidebar.columns(2)

# --- Numerical Inputs ---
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

# --- Categorical Inputs ---
st.sidebar.subheader("Other Details")

# Get unique values from the original dataframe (or define them manually if needed)
Education = st.sidebar.selectbox("Education Level", ('High School', 'Bachelor\'s', 'Master\'s', 'PhD'))
EmploymentType = st.sidebar.selectbox("Employment Type", ('Full-time', 'Part-time', 'Self-employed', 'Unemployed'))
MaritalStatus = st.sidebar.selectbox("Marital Status", ('Single', 'Married', 'Divorced'))
LoanPurpose = st.sidebar.selectbox("Loan Purpose", ('Auto', 'Business', 'Education', 'Home', 'Other'))
LoanTerm = st.sidebar.selectbox("Loan Term (Months)", (12, 24, 36, 48, 60))
HasMortgage = st.sidebar.radio("Has Mortgage?", ("Yes", "No"))
HasDependents = st.sidebar.radio("Has Dependents?", ("Yes", "No"))
HasCoSigner = st.sidebar.radio("Has Co-Signer?", ("Yes", "No"))


# === 4. Prediction Logic ===
if st.sidebar.button("Predict Loan Default Risk", type="primary"):
    
    # --- A. Create DataFrame from inputs ---
    # Create a dictionary of the input data
    input_data = {
        'Age': [Age],
        'Income': [Income],
        'LoanAmount': [LoanAmount],
        'CreditScore': [CreditScore],
        'MonthsEmployed': [MonthsEmployed],
        'NumCreditLines': [NumCreditLines],
        'InterestRate': [InterestRate],
        'DTIRatio': [DTIRatio],
        'Education': [Education],
        'EmploymentType': [EmploymentType],
        'MaritalStatus': [MaritalStatus],
        'HasMortgage': [HasMortgage],
        'HasDependents': [HasDependents],
        'LoanPurpose': [LoanPurpose],
        'HasCoSigner': [HasCoSigner],
        'LoanTerm': [LoanTerm]
    }
    
    # Create a pandas DataFrame
    # We must ensure the column order is the same as when we trained
    input_df = pd.DataFrame(input_data)

    # --- B. Preprocess the input data ---
    try:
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
            Based on our model, this profile shares characteristics with a high percentage of past defaulters.
            Further manual review is strongly recommended.
            """)
        else:
            st.success(f"Low Risk: {prediction_prob*100:.2f}% Probability of Default")
            st.info("""
            **Recommendation:** This application appears to be low risk.
            The applicant's profile aligns with past customers who successfully paid off their loans.
            """)
            
    except Exception as e:
        st.error(f"An error occurred during prediction: {e}")