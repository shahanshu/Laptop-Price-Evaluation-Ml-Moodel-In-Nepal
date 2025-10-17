from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pickle
import numpy as np
import pandas as pd
from typing import Optional

app = FastAPI(title="Laptop Price Predictor API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic model for input validation
class LaptopSpecs(BaseModel):
    Company: str
    TypeName: str
    Ram: int
    Weight: float
    Touchscreen: int
    IPS_Panel: int
    ppi: int
    Cpu_Type: str
    Cpu_Brand_Group: str
    Cpu_Speed_GHz: float
    HDD_GB: int
    SSD_GB: int
    Gpu_Brand: str
    Gpu_Type: str
    Is_Dedicated: int
    os: str

# Load model (you'll need to have your model.pkl file)
try:
    with open('model.pkl', 'rb') as file:
        model = pickle.load(file)
except FileNotFoundError:
    print("Warning: model.pkl not found. Using dummy model.")
    model = None

@app.get("/")
async def root():
    return {"message": "Laptop Price Predictor API", "status": "running"}

@app.post("/predict")
async def predict_price(laptop_specs: LaptopSpecs):
    try:
        if model is None:
            # Dummy prediction for testing
            dummy_price = 800 + (laptop_specs.Ram * 50) + (laptop_specs.SSD_GB * 0.5)
            prediction_log = np.log(dummy_price)
        else:
            # Convert input to DataFrame
            input_data = pd.DataFrame({
                'Company': [laptop_specs.Company],
                'TypeName': [laptop_specs.TypeName],
                'Ram': [laptop_specs.Ram],
                'Weight': [laptop_specs.Weight],
                'Touchscreen': [laptop_specs.Touchscreen],
                'IPS Panel': [laptop_specs.IPS_Panel],
                'ppi': [laptop_specs.ppi],
                'Cpu_Type': [laptop_specs.Cpu_Type],
                'Cpu_Brand_Group': [laptop_specs.Cpu_Brand_Group],
                'Cpu_Speed_GHz': [laptop_specs.Cpu_Speed_GHz],
                'HDD_GB': [laptop_specs.HDD_GB],
                'SSD_GB': [laptop_specs.SSD_GB],
                'Gpu_Brand': [laptop_specs.Gpu_Brand],
                'Gpu_Type': [laptop_specs.Gpu_Type],
                'Is_Dedicated': [laptop_specs.Is_Dedicated],
                'os': [laptop_specs.os]
            })
            
            prediction_log = model.predict(input_data)[0]
        
        # Convert to actual price and NPR
        prediction_euros = np.exp(prediction_log)
        conversion_rate = 163.84
        price_npr = prediction_euros * conversion_rate
        
        # Determine price range
        if price_npr < 500 * conversion_rate:
            price_range = "Budget Range"
            range_description = "This configuration falls in the affordable segment"
        elif price_npr < 1000 * conversion_rate:
            price_range = "Mid-Range"
            range_description = "Balanced performance and price"
        elif price_npr < 2000 * conversion_rate:
            price_range = "Premium Range"
            range_description = "High-performance specifications"
        else:
            price_range = "High-End"
            range_description = "Top-tier performance and features"
        
        return {
            "prediction_euros": round(prediction_euros, 2),
            "prediction_npr": round(price_npr, 2),
            "conversion_rate": conversion_rate,
            "price_range": price_range,
            "range_description": range_description,
            "specifications": {
                "ram": laptop_specs.Ram,
                "ssd": laptop_specs.SSD_GB,
                "cpu_type": laptop_specs.Cpu_Type,
                "gpu_brand": laptop_specs.Gpu_Brand,
                "gpu_type": laptop_specs.Gpu_Type,
                "weight": laptop_specs.Weight,
                "ppi": laptop_specs.ppi
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.get("/specs/options")
async def get_spec_options():
    """Return available options for dropdowns"""
    return {
        "companies": ['Dell', 'HP', 'Lenovo', 'Asus', 'Acer', 'MSI', 'Toshiba', 
                     'Apple', 'Samsung', 'LG', 'Razer', 'Mediacom', 'Microsoft', 
                     'Google', 'Fujitsu', 'Huawei', 'Xiaomi', 'Vero', 'Chuwi'],
        "types": ['Notebook', 'Gaming', 'Ultrabook', '2 in 1 Convertible', 
                 'Workstation', 'Netbook'],
        "cpu_types": ['Core i3', 'Core i5', 'Core i7', 'Core i9', 'Ryzen 3', 
                     'Ryzen 5', 'Ryzen 7', 'Ryzen 9', 'Celeron', 'Pentium', 
                     'Atom', 'E-Series', 'Other'],
        "cpu_brands": ['Intel Core i3', 'Intel Core i5', 'Intel Core i7', 
                      'AMD Processor', 'Other Intel Processor', 'Other'],
        "gpu_brands": ['Nvidia', 'AMD', 'Intel', 'Other'],
        "gpu_types": ['GeForce', 'Radeon', 'Iris', 'HD Graphics', 'Other'],
        "os_options": ['Windows', 'Mac', 'Others/No OS/Linux'],
        "ssd_options": [0, 128, 256, 512, 1024, 2048],
        "hdd_options": [0, 256, 512, 1024, 2000]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)