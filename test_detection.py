"""
Test script for the object detection module
"""
import cv2
import time
from object_detection import ObjectDetector

def test_object_detection():
    """Test the object detection functionality"""
    print("Initializing object detector...")
    detector = ObjectDetector()
    
    print("Starting camera...")
    success = detector.start_camera()
    
    if not success:
        print("Failed to start camera")
        return
    
    print("Camera started successfully")
    print("Available classes:", detector.get_available_classes()[:10], "...")
    
    # Test audio
    print("Testing audio...")
    detector.tts_engine.say("Object detection system is ready")
    detector.tts_engine.runAndWait()
    
    print("Capturing a few frames...")
    for i in range(30):  # Capture 30 frames
        ret, frame = detector.camera.read()
        if ret:
            processed_frame, detections = detector.detect_objects(frame)
            print(f"Frame {i+1}: Detected {len(detections)} objects")
            
            # Show first few detections
            for j, detection in enumerate(detections[:3]):
                print(f"  {j+1}. {detection['class']} ({detection['confidence']:.2f})")
            
            # Test audio announcement if objects detected
            if detections and i == 10:  # Announce on 10th frame if objects detected
                detector.announce_detections(detections)
        else:
            print(f"Failed to read frame {i+1}")
    
    print("Stopping camera...")
    detector.stop_camera()
    print("Test completed")

if __name__ == "__main__":
    test_object_detection()