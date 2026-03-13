import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import matplotlib.pyplot as plt

def generate_server_logs(n_samples=3000):
    """Generates synthetic API request logs for SaaS/Web platforms."""
    np.random.seed(42)
    
    # Normal traffic simulation
    # Endpoints: 0=/login, 1=/get_data, 2=/checkout
    endpoints = np.random.choice([0, 1, 2], size=n_samples, p=[0.2, 0.6, 0.2])
    
    # Normal response times (milliseconds) - varies by endpoint
    response_times = np.zeros(n_samples)
    response_times[endpoints == 0] = np.random.normal(150, 20, sum(endpoints == 0))
    response_times[endpoints == 1] = np.random.normal(80, 10, sum(endpoints == 1))
    response_times[endpoints == 2] = np.random.normal(300, 50, sum(endpoints == 2))
    
    # CPU Usage (%)
    cpu_usage = np.random.normal(40, 10, n_samples)
    
    df = pd.DataFrame({
        'Endpoint': endpoints,
        'Response_Time_ms': response_times,
        'CPU_Usage_Percent': cpu_usage
    })
    
    # --- ANOMALY INJECTION (Moments when the system starts to crash) ---
    # 1. Database Lock: Checkout process suddenly takes too long
    anomaly_idx_1 = np.random.choice(df[df['Endpoint'] == 2].index, size=30, replace=False)
    df.loc[anomaly_idx_1, 'Response_Time_ms'] *= np.random.uniform(4, 8, size=30)
    
    # 2. CPU Spike (Start of a DDoS attack or memory leak)
    anomaly_idx_2 = np.random.choice(df.index, size=20, replace=False)
    df.loc[anomaly_idx_2, 'CPU_Usage_Percent'] = np.random.uniform(95, 100, size=20)
    
    return df

# 1. Generate Data
print("Generating synthetic server logs...")
df_logs = generate_server_logs()

# 2. Train the Isolation Forest Model (Assuming only 2% of the data are anomalies)
# Isolation Forest works unsupervised, finding outliers that deviate from "normal" data.
model = IsolationForest(contamination=0.02, random_state=42)

# Train the model and make predictions (-1: Anomaly, 1: Normal)
features = ['Endpoint', 'Response_Time_ms', 'CPU_Usage_Percent']
df_logs['Anomaly'] = model.fit_predict(df_logs[features])

# 3. Analyze Results
anomalies = df_logs[df_logs['Anomaly'] == -1]
print(f"\nTotal Requests Analyzed: {len(df_logs)}")
print(f"Number of Anomalous Requests Detected: {len(anomalies)}")
print("\nSample Detected Anomalies (System Bottlenecks):")
print(anomalies[['Endpoint', 'Response_Time_ms', 'CPU_Usage_Percent']].head(5))