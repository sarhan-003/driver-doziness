import math

# Landmark indices for MediaPipe Face Mesh
# Left eye indices
LEFT_EYE = [33, 160, 158, 133, 153, 144]
# Right eye indices
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

def euclidean_distance(p1, p2):
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

class EyeDetector:
    def __init__(self):
        pass

    def get_ear(self, landmarks, eye_indices, frame_width, frame_height):
        # Get coordinates of eye landmarks
        pts = [(int(landmarks[i].x * frame_width), int(landmarks[i].y * frame_height)) for i in eye_indices]
        
        # Calculate distances between vertical eye landmarks
        v1 = euclidean_distance(pts[1], pts[5])
        v2 = euclidean_distance(pts[2], pts[4])
        
        # Calculate distance between horizontal eye landmarks
        h = euclidean_distance(pts[0], pts[3])
        
        # Calculate EAR
        if h == 0:
            return 0
        ear = (v1 + v2) / (2.0 * h)
        return ear

    def calculate_ear(self, face_landmarks, frame_width, frame_height):
        left_ear = self.get_ear(face_landmarks.landmark, LEFT_EYE, frame_width, frame_height)
        right_ear = self.get_ear(face_landmarks.landmark, RIGHT_EYE, frame_width, frame_height)
        
        # Average EAR
        avg_ear = (left_ear + right_ear) / 2.0
        return avg_ear
