import csv
import os
from datetime import datetime
from utils.config import LOG_FILE

def init_logger():
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['Timestamp', 'Alert_Type', 'Fatigue_Score'])

def log_event(alert_type, fatigue_score):
    with open(LOG_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([timestamp, alert_type, round(fatigue_score, 2)])
