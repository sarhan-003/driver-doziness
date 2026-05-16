import cv2
import numpy as np

class HeadPoseEstimator:
    def __init__(self):
        # 3D model points of the face (generic face model)
        self.model_points = np.array([
            (0.0, 0.0, 0.0),             # Nose tip 1
            (0.0, -330.0, -65.0),        # Chin 2
            (-225.0, 170.0, -135.0),     # Left eye left corner 3
            (225.0, 170.0, -135.0),      # Right eye right corner 4
            (-150.0, -150.0, -125.0),    # Left Mouth corner 5
            (150.0, -150.0, -125.0)      # Right mouth corner 6
        ])

    def estimate_pose(self, face_landmarks, frame_width, frame_height):
        landmarks = face_landmarks.landmark
        
        # 2D image points based on landmarks
        image_points = np.array([
            (landmarks[1].x * frame_width, landmarks[1].y * frame_height),      # Nose tip
            (landmarks[152].x * frame_width, landmarks[152].y * frame_height),  # Chin
            (landmarks[33].x * frame_width, landmarks[33].y * frame_height),    # Left eye corner
            (landmarks[263].x * frame_width, landmarks[263].y * frame_height),  # Right eye corner
            (landmarks[61].x * frame_width, landmarks[61].y * frame_height),    # Left mouth corner
            (landmarks[291].x * frame_width, landmarks[291].y * frame_height)   # Right mouth corner
        ], dtype="double")

        # Camera internals
        focal_length = frame_width
        center = (frame_width / 2, frame_height / 2)
        camera_matrix = np.array(
            [[focal_length, 0, center[0]],
             [0, focal_length, center[1]],
             [0, 0, 1]], dtype="double"
        )

        dist_coeffs = np.zeros((4, 1)) # Assuming no lens distortion
        
        # Solve PnP
        success, rotation_vector, translation_vector = cv2.solvePnP(
            self.model_points, image_points, camera_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE)
            
        # Get Euler angles
        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        angles, mtxR, mtxQ, Qx, Qy, Qz = cv2.RQDecomp3x3(rotation_matrix)
        
        pitch, yaw, roll = angles[0], angles[1], angles[2]
        
        return pitch, yaw, roll
