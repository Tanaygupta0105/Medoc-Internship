import requests
import random
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

# Sample Data
NAMES = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank", "Grace", "Heidi"]
TYPES = ["PAID", "ONLINE", "WALKIN", "EMERGENCY"]

def simulate_day():
    print(f"Starting simulation at {datetime.now()}")
    
    for i in range(10):
        # Simulate random patient arrival
        name = random.choice(NAMES)
        p_type = random.choice(TYPES)
        # Give higher chance for normal patients
        if p_type == "EMERGENCY" and random.random() > 0.3:
             p_type = "WALKIN"

        patient_data = {
            "name": f"{name}_{i}",
            "type": p_type,
            "token_id": 100 + i
        }
        
        try:
            print(f"[{i+1}/10] Registering: {patient_data['name']} ({patient_data['type']})")
            if p_type == "EMERGENCY":
                print(">>> 🚨 EMERGENCY PATIENT DETECTED! CUTTING THE LINE! 🚨 <<<")
            
            response = requests.post(f"{BASE_URL}/register", json=patient_data)
            print(f"Response: {response.json()}")
        except Exception as e:
            print(f"Error connecting to server: {e}")

        # Randomly introduce a delay
        if i == 5:
            print("\n*** SIMULATING DOCTOR DELAY ***")
            try:
                requests.post(f"{BASE_URL}/delay?minutes=30")
            except Exception as e:
                print(f"Error reporting delay: {e}")

        time.sleep(1) # Sleep to see output clearly

    print("\nFinal Queue Status:")
    try:
        queue = requests.get(f"{BASE_URL}/queue").json()
        for idx, item in enumerate(queue):
            print(f"{idx+1}. {item['patient']} ({item['type']}) - ETA: {item['estimated_time']}")
    except Exception as e:
        print(f"Error getting queue: {e}")

if __name__ == "__main__":
    # Wait for server to start if running via script runner (manual step usually, but for simulation let's assume server is up)
    # Check if server is up
    try:
        requests.get(f"{BASE_URL}/docs")
    except:
        print("Server might not be running. Please start uvicorn backend_opd.main:app --reload")
    
    simulate_day()
