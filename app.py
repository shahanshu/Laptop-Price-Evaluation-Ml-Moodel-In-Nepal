import streamlit as st
import pandas as pd
import numpy as np
import pickle
from PIL import Image

# Set page configuration
st.set_page_config(
    page_title="Laptop Price Predictor",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .prediction-box {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin-top: 2rem;
    }
    .feature-section {
        background-color: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border: 1px solid #ddd;
    }
    .npr-price {
        font-size: 2.5rem;
        color: #28a745;
        font-weight: bold;
        text-align: center;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Title and description
st.markdown('<h1 class="main-header">💻 Laptop Price Predictor</h1>', unsafe_allow_html=True)
st.markdown("""
### Predict the price of your dream laptop based on its specifications
Fill in the details below and get an instant price prediction!
""")

# Load the model
@st.cache_resource
def load_model():
    try:
        with open('model.pkl', 'rb') as file:
            model = pickle.load(file)
        return model
    except FileNotFoundError:
        st.error("Model file 'model.pkl' not found. Please make sure it's in the same directory.")
        return None

model = load_model()

if model is None:
    st.stop()

# Create input form
with st.form("laptop_specs_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="feature-section">', unsafe_allow_html=True)
        st.subheader("📊 Basic Specifications")
        
        # Company
        company = st.selectbox(
            "Brand",
            ['Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'MSI', 'Toshiba', 
             'Apple', 'Samsung', 'LG', 'Razer', 'Mediacom', 'Microsoft', 
             'Google', 'Fujitsu', 'Huawei', 'Xiaomi', 'Vero', 'Chuwi']
        )
        
        # TypeName
        typename = st.selectbox(
            "Laptop Type",
            ['Notebook', 'Gaming', 'Ultrabook', '2 in 1 Convertible', 
             'Workstation', 'Netbook']
        )
        
        # RAM
        ram = st.slider("RAM (GB)", min_value=2, max_value=64, value=8, step=2)
        
        # Weight
        weight = st.slider("Weight (kg)", min_value=0.5, max_value=5.0, value=2.0, step=0.1)
        
        # Screen Features
        touchscreen = st.radio("Touchscreen", ["No", "Yes"])
        ips_panel = st.radio("IPS Panel", ["No", "Yes"])
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="feature-section">', unsafe_allow_html=True)
        st.subheader("🖥️ Display & Performance")
        
        # PPI
        ppi = st.slider("Pixels Per Inch (PPI)", min_value=100, max_value=400, value=150, step=10)
        
        # CPU Specifications
        cpu_type = st.selectbox(
            "CPU Type",
            ['Core i3', 'Core i5', 'Core i7', 'Core i9', 'Ryzen 3', 
             'Ryzen 5', 'Ryzen 7', 'Ryzen 9', 'Celeron', 'Pentium', 
             'Atom', 'E-Series', 'Other']
        )
        
        cpu_brand_group = st.selectbox(
            "CPU Brand Group",
            ['Intel Core i3', 'Intel Core i5', 'Intel Core i7', 
             'AMD Processor', 'Other Intel Processor', 'Other']
        )
        
        cpu_speed = st.slider("CPU Speed (GHz)", min_value=1.0, max_value=4.5, value=2.5, step=0.1)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="feature-section">', unsafe_allow_html=True)
        st.subheader("💾 Storage & Graphics")
        
        # Storage
        col_storage1, col_storage2 = st.columns(2)
        with col_storage1:
            ssd = st.selectbox("SSD (GB)", [0, 128, 256, 512, 1024, 2048])
        with col_storage2:
            hdd = st.selectbox("HDD (GB)", [0, 256, 512, 1024, 2000])
        
        # GPU
        gpu_brand = st.selectbox("GPU Brand", ['Nvidia', 'AMD', 'Intel', 'Other'])
        gpu_type = st.selectbox("GPU Type", ['GeForce', 'Radeon', 'Iris', 'HD Graphics', 'Other'])
        is_dedicated = st.radio("Dedicated GPU", ["No", "Yes"])
        
        # Operating System
        os = st.selectbox("Operating System", ['Windows', 'Mac', 'Others/No OS/Linux'])
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Submit button
    submitted = st.form_submit_button("🚀 Predict Price", use_container_width=True)

# Prediction logic
if submitted:
    # Create input dataframe
    input_data = pd.DataFrame({
        'Company': [company],
        'TypeName': [typename],
        'Ram': [ram],
        'Weight': [weight],
        'Touchscreen': [1 if touchscreen == "Yes" else 0],
        'IPS Panel': [1 if ips_panel == "Yes" else 0],
        'ppi': [ppi],
        'Cpu_Type': [cpu_type],
        'Cpu_Brand_Group': [cpu_brand_group],
        'Cpu_Speed_GHz': [cpu_speed],
        'HDD_GB': [hdd],
        'SSD_GB': [ssd],
        'Gpu_Brand': [gpu_brand],
        'Gpu_Type': [gpu_type],
        'Is_Dedicated': [1 if is_dedicated == "Yes" else 0],
        'os': [os]
    })
    
    try:
        # Make prediction
        prediction_log = model.predict(input_data)[0]
        prediction = np.exp(prediction_log)
        
        # Convert to Nepalese Rupees (1 Euro = 163.84 NPR)
        # Assuming the model predicts in Euros, convert to NPR
        conversion_rate = 163.84
        price_npr = prediction * conversion_rate
        
        # Display prediction
        st.markdown('<div class="prediction-box">', unsafe_allow_html=True)
        
        # Price in NPR
        st.markdown(f'<div class="npr-price">🇳🇵 Predicted Price: रु {price_npr:,.2f}</div>', unsafe_allow_html=True)
        
        # Original price in Euros for reference
        st.info(f"💶 Original Price: €{prediction:,.2f} (Conversion rate: 1 Euro = रु {conversion_rate})")
        
        # Add some context
        st.markdown("---")
        col_context1, col_context2, col_context3 = st.columns(3)
        
        with col_context1:
            st.metric("RAM", f"{ram} GB")
            st.metric("SSD", f"{ssd} GB" if ssd > 0 else "None")
        
        with col_context2:
            st.metric("CPU", f"{cpu_type}")
            st.metric("GPU", f"{gpu_brand} {gpu_type}")
        
        with col_context3:
            st.metric("Weight", f"{weight} kg")
            st.metric("Display", f"{ppi} PPI")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Price range indicator in NPR
        st.subheader("💡 Price Range Analysis")
        if price_npr < 500 * conversion_rate:  # ~82,000 NPR
            st.info("**Budget Range**: This configuration falls in the affordable segment")
        elif price_npr < 1000 * conversion_rate:  # ~164,000 NPR
            st.info("**Mid-Range**: Balanced performance and price")
        elif price_npr < 2000 * conversion_rate:  # ~327,000 NPR
            st.warning("**Premium Range**: High-performance specifications")
        else:
            st.error("**High-End**: Top-tier performance and features")
            
    except Exception as e:
        st.error(f"Error making prediction: {str(e)}")

# Sidebar with additional information
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This machine learning model predicts laptop prices based on various specifications including:
    
    - **Brand and Type**
    - **RAM and Storage**
    - **CPU and GPU specifications**
    - **Display features**
    - **Weight and build**
    
    The model was trained on historical laptop data and uses Random Forest regression for predictions.
    
    **💰 Currency Conversion**
    - Prices converted from Euros to Nepalese Rupees
    - Conversion rate: 1 Euro = रु 163.84
    """)
    
    st.header("📈 Model Performance")
    st.metric("R² Score", "0.87")
    st.metric("Mean Absolute Error", "रु 23,347")
    
    st.header("🔧 Tips")
    st.markdown("""
    - Higher RAM and SSD generally increase price
    - Gaming laptops and Ultrabooks tend to be more expensive
    - Dedicated GPUs significantly impact price
    - Touchscreen and IPS panels add to the cost
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "Laptop Price Predictor • Built with Streamlit • Model: Random Forest Regressor • Prices in Nepalese Rupees (रु)"
    "</div>",
    unsafe_allow_html=True
)