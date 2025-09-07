import cv2
import numpy as np
from ultralytics import YOLO
import threading
import time
from typing import List, Tuple, Dict, Any
import pyttsx3
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ObjectDetector:
    def __init__(self, model_name: str = "yolov8n.pt"):
        """
        Initialize the ObjectDetector with a YOLO model.
        
        Args:
            model_name (str): Name of the YOLO model to use. Default is yolov8n.pt (nano version for speed)
        """
        self.model = YOLO(model_name)
        self.camera = None
        self.is_detecting = False
        self.current_frame = None
        self.detections = []
        self.lock = threading.Lock()
        # Initialize text-to-speech engine
        self.tts_engine = pyttsx3.init()
        # Set speech rate (optional)
        self.tts_engine.setProperty('rate', 150)
        # Keep track of last announced objects to avoid repetition
        self.last_announced_objects = set()
        self.announcement_cooldown = 5.0  # seconds
        self.last_announcement_time = time.time()
        
    def start_camera(self, camera_index: int = 0) -> bool:
        """
        Start the camera feed.
        
        Args:
            camera_index (int): Index of the camera to use. Default is 0 (primary camera)
            
        Returns:
            bool: True if camera started successfully, False otherwise
        """
        logger.info(f"Attempting to start camera with index {camera_index}")
        
        # Release existing camera if it exists
        if self.camera is not None:
            logger.info("Releasing existing camera")
            self.camera.release()
            
        # Initialize camera
        self.camera = cv2.VideoCapture(camera_index)
        
        # Check if camera opened successfully
        if not self.camera.isOpened():
            logger.error(f"Failed to open camera with index {camera_index}")
            return False
            
        # Set camera properties for better performance
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_FPS, 30)
        
        # Test read a frame to ensure camera is working
        ret, frame = self.camera.read()
        if not ret:
            logger.error("Failed to read test frame from camera")
            self.camera.release()
            self.camera = None
            return False
            
        logger.info(f"Camera started successfully with index {camera_index}")
        return True
    
    def stop_camera(self):
        """Stop the camera feed and release resources."""
        logger.info("Stopping camera")
        self.is_detecting = False
        if self.camera is not None:
            logger.info("Releasing camera")
            self.camera.release()
            self.camera = None
        # Clear frame and detections
        with self.lock:
            self.current_frame = None
            self.detections = []
    
    def detect_objects(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
        """
        Detect objects in a frame using YOLO model.
        
        Args:
            frame (np.ndarray): Input frame
            
        Returns:
            Tuple[np.ndarray, List[Dict[str, Any]]]: Frame with bounding boxes and list of detections
        """
        try:
            results = self.model(frame)
            detections = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
                        
                        # Get confidence and class
                        confidence = float(box.conf[0].cpu())
                        class_id = int(box.cls[0].cpu())
                        class_name = self.model.names[class_id]
                        
                        # Draw bounding box
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        
                        # Draw label
                        label = f"{class_name}: {confidence:.2f}"
                        cv2.putText(frame, label, (x1, y1 - 10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                        
                        # Store detection info
                        detections.append({
                            "class": class_name,
                            "confidence": confidence,
                            "bbox": [int(x1), int(y1), int(x2), int(y2)]
                        })
            
            return frame, detections
        except Exception as e:
            logger.error(f"Error in detect_objects: {str(e)}")
            return frame, []
    
    def announce_detections(self, detections: List[Dict[str, Any]]):
        """
        Generate audio announcement for detected objects.
        
        Args:
            detections (List[Dict[str, Any]]): List of detected objects
        """
        current_time = time.time()
        
        # Only announce if enough time has passed since last announcement
        if current_time - self.last_announcement_time < self.announcement_cooldown:
            return
            
        # Get unique object classes detected
        current_objects = set(detection["class"] for detection in detections)
        
        # Find new objects that weren't announced recently
        new_objects = current_objects - self.last_announced_objects
        
        if new_objects:
            # Create announcement text
            if len(new_objects) == 1:
                announcement = f"Detected {list(new_objects)[0]}"
            else:
                objects_list = list(new_objects)
                announcement = f"Detected {', '.join(objects_list[:-1])} and {objects_list[-1]}"
            
            # Speak the announcement
            try:
                self.tts_engine.say(announcement)
                self.tts_engine.runAndWait()
            except Exception as e:
                logger.error(f"Error in text-to-speech: {str(e)}")
            
            # Update last announced objects and time
            self.last_announced_objects = current_objects
            self.last_announcement_time = current_time
    
    def start_detection(self):
        """Start the object detection process in a separate thread."""
        if self.camera is None:
            logger.error("Camera not started. Call start_camera() first.")
            raise RuntimeError("Camera not started. Call start_camera() first.")
            
        logger.info("Starting detection")
        self.is_detecting = True
        detection_thread = threading.Thread(target=self._detection_loop)
        detection_thread.daemon = True
        detection_thread.start()
    
    def _detection_loop(self):
        """Internal loop for continuous object detection."""
        logger.info("Detection loop started")
        frame_count = 0
        last_log_time = time.time()
        
        while self.is_detecting:
            try:
                if self.camera is None:
                    logger.warning("Camera is None, sleeping")
                    time.sleep(0.1)
                    continue
                    
                ret, frame = self.camera.read()
                if not ret:
                    logger.warning("Failed to read frame from camera")
                    time.sleep(0.1)
                    continue
                
                # Log frame capture rate every 30 frames
                frame_count += 1
                current_time = time.time()
                if current_time - last_log_time > 1.0:  # Log every second
                    logger.info(f"Captured {frame_count} frames in the last second")
                    frame_count = 0
                    last_log_time = current_time
                
                # Detect objects in the frame
                processed_frame, detections = self.detect_objects(frame)
                
                # Generate audio announcements for detections
                if detections:
                    self.announce_detections(detections)
                
                # Update shared data with thread safety
                with self.lock:
                    self.current_frame = processed_frame.copy() if processed_frame is not None else frame.copy()
                    self.detections = detections
                    
            except Exception as e:
                logger.error(f"Error in detection loop: {str(e)}")
                logger.error(traceback.format_exc())
                time.sleep(0.1)
            
            # Control frame rate (approximately 30 FPS)
            time.sleep(1/30)
        logger.info("Detection loop ended")
    
    def get_current_frame(self) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
        """
        Get the current processed frame and detections.
        
        Returns:
            Tuple[np.ndarray, List[Dict[str, Any]]]: Current frame and detections
        """
        with self.lock:
            # Log the state for debugging
            frame_available = self.current_frame is not None
            detections_count = len(self.detections) if self.detections else 0
            logger.debug(f"Getting current frame - Available: {frame_available}, Detections: {detections_count}")
            
            # Return None if current_frame is None, otherwise return a copy
            frame = self.current_frame.copy() if self.current_frame is not None else None
            detections = self.detections.copy() if self.detections is not None else []
            return frame, detections
    
    def get_available_classes(self) -> List[str]:
        """
        Get list of available object classes.
        
        Returns:
            List[str]: List of class names
        """
        return list(self.model.names.values())

# Global instance of ObjectDetector
detector = ObjectDetector()