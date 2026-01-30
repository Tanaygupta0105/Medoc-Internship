from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import heapq

app = FastAPI()

# Data Models
class Patient(BaseModel):
    name: str
    type: str  # "EMERGENCY", "PAID", "ONLINE", "WALKIN"
    token_id: int

class Token(BaseModel):
    patient: Patient
    estimated_time: datetime
    status: str = "WAITING" # WAITING, COMPLETED, CANCELLED

# Priority Logic: Lower number = Higher priority
PRIORITY_MAP = {
    "EMERGENCY": 0,
    "PAID": 1,
    "ONLINE": 2,
    "WALKIN": 2
}

# In-memory storage (Simulation)
opd_queue = [] # This will be our heap
current_time = datetime.now().replace(second=0, microsecond=0)
slot_duration = 15 # minutes per patient

# Counter for unique heap items to handle priority ties
counter = 0

@app.post("/register")
def register_patient(patient: Patient):
    """
    Registers a patient and calculates estimated time.
    Emergency patients get inserted at the front of the logic.
    """
    global counter
    priority = PRIORITY_MAP.get(patient.type, 3)
    
    # Calculate time: If queue is empty, now. Else, end of last patient.
    # Note: For EMERGENCY, real logic would shift everyone. 
    # For this simulation, we use priority heap to determine ORDER.
    
    # Using a counter as a tie-breaker for same priority items
    counter += 1
    heapq.heappush(opd_queue, (priority, counter, patient.token_id, patient))
    return {"status": "Registered", "priority": priority, "estimated_time": "Check /queue for updates"}

@app.get("/queue")
def get_queue():
    """
    Returns the sorted queue based on priority. 
    This shows how Emergency patients jump the queue.
    """
    # Sort copy of queue to show current order
    sorted_q = sorted(opd_queue, key=lambda x: (x[0], x[1]))
    
    # Recalculate estimated times dynamically based on current order
    schedule = []
    base_time = datetime.now()
    if sorted_q:
         # simple simulation logic, start from now or current_time
         # Assuming 'current_time' tracks the simulated progress
         base_time = max(base_time, current_time)

    for item in sorted_q:
        schedule.append({
            "token": item[2],
            "patient": item[3].name,
            "type": item[3].type,
            "estimated_time": base_time
        })
        base_time += timedelta(minutes=slot_duration)
        
    return schedule

@app.post("/delay")
def report_delay(minutes: int):
    """
    Simulates a doctor delay. Pushes all times back.
    """
    global current_time
    current_time += timedelta(minutes=minutes)
    return {"message": f"System updated. All appointments delayed by {minutes} mins."}
