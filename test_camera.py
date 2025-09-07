import cv2
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_camera():
    """Test camera access"""
    logger.info("Testing camera access...")
    
    # Try different camera indices
    for i in range(3):
        logger.info(f"Trying camera index {i}")
        cap = cv2.VideoCapture(i)
        
        if cap.isOpened():
            logger.info(f"Camera {i} opened successfully")
            
            # Try to read a frame
            ret, frame = cap.read()
            if ret:
                logger.info(f"Successfully read frame from camera {i}")
                logger.info(f"Frame shape: {frame.shape}")
                
                # Release the camera
                cap.release()
                return i
            else:
                logger.warning(f"Failed to read frame from camera {i}")
                cap.release()
        else:
            logger.warning(f"Failed to open camera {i}")
    
    logger.error("No working camera found")
    return None

if __name__ == "__main__":
    camera_index = test_camera()
    if camera_index is not None:
        print(f"Working camera found at index {camera_index}")
    else:
        print("No working camera found")