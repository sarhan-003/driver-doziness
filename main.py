import cv2
import threading
import time
import os
from datetime import datetime

from gui.dashboard import Dashboard
from detector.face_detector import FaceDetector
from detector.eye_detector import EyeDetector
from detector.yawn_detector import YawnDetector
from detector.head_pose import HeadPoseEstimator
from utils.alarms import AlarmSystem
from utils.logger import init_logger, log_event
import utils.config as config

class DrowsinessSystem:
    def __init__(self):
        self.face_detector = FaceDetector()
        self.eye_detector = EyeDetector()
        self.yawn_detector = YawnDetector()
        self.head_pose = HeadPoseEstimator()
        self.alarm_system = AlarmSystem()
        
        init_logger()

        # State variables
        self.is_running = False
        self.cap = None
        self.frame = None
        
        # Counters
        self.drowsy_frames = 0
        self.yawn_frames = 0
        self.distracted_frames = 0
        
        # Thresholds (can be updated via GUI)
        self.ear_threshold = config.EAR_THRESHOLD
        self.mar_threshold = config.MAR_THRESHOLD
        
        # Metrics
        self.current_ear = 0.0
        self.current_mar = 0.0
        self.fatigue_score = 0.0
        self.status = "INACTIVE"

        # GUI
        self.dashboard = Dashboard(
            start_callback=self.start_system,
            stop_callback=self.stop_system,
            update_thresholds_callback=self.update_thresholds
        )

    def update_thresholds(self, ear, mar):
        self.ear_threshold = ear
        self.mar_threshold = mar

    def start_system(self):
        if not self.is_running:
            self.cap = cv2.VideoCapture(0)
            self.is_running = True
            self.status = "ACTIVE"
            # Start camera thread
            threading.Thread(target=self.camera_loop, daemon=True).start()
            # Start UI update loop
            self.update_gui()

    def stop_system(self):
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.alarm_system.stop_alarm()
        self.status = "INACTIVE"

    def process_frame(self, frame):
        # We need a copy of the frame to draw on, leaving original untouched for processing if needed
        draw_frame = frame.copy()
        h, w, _ = draw_frame.shape
        results = self.face_detector.process(draw_frame)
        
        status = "ACTIVE"
        ear = 0.0
        mar = 0.0
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Calculate EAR
                ear = self.eye_detector.calculate_ear(face_landmarks, w, h)
                # Calculate MAR
                mar = self.yawn_detector.calculate_mar(face_landmarks, w, h)
                # Calculate Head Pose
                pitch, yaw, roll = self.head_pose.estimate_pose(face_landmarks, w, h)
                
                # Logic for Drowsiness
                if ear < self.ear_threshold:
                    self.drowsy_frames += 1
                    self.fatigue_score += 0.5
                else:
                    self.drowsy_frames = max(0, self.drowsy_frames - 1)
                    self.fatigue_score = max(0, self.fatigue_score - 0.1)

                # Logic for Yawning
                if mar > self.mar_threshold:
                    self.yawn_frames += 1
                    self.fatigue_score += 0.2
                else:
                    self.yawn_frames = max(0, self.yawn_frames - 1)
                    
                # Logic for Distraction (e.g. looking down or away)
                # Absolute pitch > 15 or absolute yaw > 15
                if abs(pitch) > config.HEAD_POSE_THRESHOLD or abs(yaw) > config.HEAD_POSE_THRESHOLD:
                    self.distracted_frames += 1
                else:
                    self.distracted_frames = max(0, self.distracted_frames - 1)

                # Status updates and Alerts
                if self.drowsy_frames > config.CONSECUTIVE_FRAMES_DROWSY:
                    status = "CRITICAL ALERT!"
                    self.alarm_system.play_alarm()
                    log_event("DROWSY", self.fatigue_score)
                    self.capture_screenshot(draw_frame, "drowsy")
                    
                elif self.yawn_frames > config.CONSECUTIVE_FRAMES_YAWN:
                    status = "SLEEPY"
                    self.alarm_system.play_voice_warning("You are yawning. Take a break.")
                    log_event("YAWN", self.fatigue_score)
                    
                elif self.distracted_frames > config.CONSECUTIVE_FRAMES_DISTRACTED:
                    status = "DISTRACTED"
                    self.alarm_system.play_voice_warning("Please keep your eyes on the road.")
                    log_event("DISTRACTED", self.fatigue_score)
                else:
                    self.alarm_system.stop_alarm()
                    if self.drowsy_frames > config.CONSECUTIVE_FRAMES_DROWSY // 2:
                        status = "SLEEPY"
                        
        else:
            # No face detected
            self.distracted_frames += 1
            if self.distracted_frames > config.CONSECUTIVE_FRAMES_DISTRACTED:
                status = "DISTRACTED"
                self.alarm_system.play_voice_warning("Face not detected. Keep your eyes on the road.")
        
        self.current_ear = ear
        self.current_mar = mar
        self.status = status if status != "ACTIVE" else "ACTIVE"
        
        # Optional: Draw text on frame
        cv2.putText(draw_frame, f"EAR: {ear:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(draw_frame, f"MAR: {mar:.2f}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return draw_frame

    def capture_screenshot(self, frame, alert_type):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{config.SCREENSHOTS_DIR}/{alert_type}_{timestamp}.jpg"
        if not os.path.exists(filename):
            cv2.imwrite(filename, frame)

    def camera_loop(self):
        while self.is_running:
            if self.cap is not None and self.cap.isOpened():
                ret, frame = self.cap.read()
                if not ret:
                    continue
                    
                # Process the frame for CV
                processed_frame = self.process_frame(frame)
                
                # Store the frame for GUI
                self.frame = processed_frame
            time.sleep(0.03) # Cap at ~30 FPS

    def update_gui(self):
        if self.is_running:
            if self.frame is not None:
                self.dashboard.update_frame(self.frame)
                status_to_display = self.status
                if self.status == "CRITICAL ALERT!":
                     status_to_display = "ALERT"
                self.dashboard.update_stats(self.current_ear, self.current_mar, self.fatigue_score, status_to_display)
            
            # Schedule next update (approx 30fps)
            self.dashboard.after(30, self.update_gui)

    def run(self):
        self.dashboard.mainloop()
        self.stop_system()

if __name__ == "__main__":
    app = DrowsinessSystem()
    app.run()
