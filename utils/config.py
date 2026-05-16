import os

# Thresholds
EAR_THRESHOLD = 0.25      # Eye Aspect Ratio threshold below which eyes are considered closed
MAR_THRESHOLD = 0.6       # Mouth Aspect Ratio threshold above which is considered yawning
HEAD_POSE_THRESHOLD = 15  # Degrees of head rotation to be considered distracted

# Frame counts to trigger alerts
CONSECUTIVE_FRAMES_DROWSY = 15  # Approx 1 second at 15-20 FPS
CONSECUTIVE_FRAMES_YAWN = 10
CONSECUTIVE_FRAMES_DISTRACTED = 20

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
DATA_DIR = os.path.join(BASE_DIR, 'data')
SCREENSHOTS_DIR = os.path.join(DATA_DIR, 'screenshots')
LOG_FILE = os.path.join(DATA_DIR, 'logs.csv')

ALARM_SOUND_PATH = os.path.join(ASSETS_DIR, 'alarm.wav')

# Create directories if they don't exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)
