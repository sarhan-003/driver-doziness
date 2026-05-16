import math

class YawnDetector:
    def __init__(self):
        pass

    def euclidean_distance(self, p1, p2):
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

    def calculate_mar(self, face_landmarks, frame_width, frame_height):
        # Extract mouth coordinates using MediaPipe landmarks
        landmarks = face_landmarks.landmark
        
        left_corner = (landmarks[61].x * frame_width, landmarks[61].y * frame_height)
        right_corner = (landmarks[291].x * frame_width, landmarks[291].y * frame_height)
        top_lip = (landmarks[0].x * frame_width, landmarks[0].y * frame_height)
        bottom_lip = (landmarks[17].x * frame_width, landmarks[17].y * frame_height)
        
        # Vertical distance
        v = self.euclidean_distance(top_lip, bottom_lip)
        # Horizontal distance
        h = self.euclidean_distance(left_corner, right_corner)
        
        if h == 0:
            return 0
        
        mar = v / h
        return mar
