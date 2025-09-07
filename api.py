from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
import cv2
import numpy as np
from object_detection import detector
import io
import traceback
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")

@router.post("/start_camera")
async def start_camera(camera_index: int = 0):
    """Start the camera feed."""
    try:
        logger.info(f"Starting camera with index {camera_index}")
        success = detector.start_camera(camera_index)
        if success:
            logger.info("Camera started successfully")
            return {"message": "Camera started successfully"}
        else:
            logger.error("Failed to start camera")
            raise HTTPException(status_code=500, detail="Failed to start camera")
    except Exception as e:
        logger.error(f"Error starting camera: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/start_detection")
async def start_detection():
    """Start object detection."""
    try:
        logger.info("Starting detection")
        # Check if camera is active before starting detection
        if detector.camera is None:
            logger.error("Camera not started. Call start_camera() first.")
            raise HTTPException(status_code=400, detail="Camera not started. Call start_camera() first.")
        
        detector.start_detection()
        logger.info("Detection started successfully")
        return {"message": "Object detection started"}
    except Exception as e:
        logger.error(f"Error starting detection: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stop_camera")
async def stop_camera():
    """Stop the camera feed."""
    try:
        logger.info("Stopping camera")
        detector.stop_camera()
        logger.info("Camera stopped successfully")
        return {"message": "Camera stopped"}
    except Exception as e:
        logger.error(f"Error stopping camera: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/current_frame")
async def get_current_frame():
    """Get the current camera frame with object detections."""
    try:
        logger.debug("Getting current frame")
        frame, detections = detector.get_current_frame()
        
        # If no frame is available but camera should be active, return a placeholder
        if frame is None:
            # Check if detection is supposed to be active
            if hasattr(detector, 'is_detecting') and detector.is_detecting:
                logger.info("No frame available but detection is active, camera might be initializing")
                # Return a black frame as placeholder
                black_frame = np.zeros((480, 640, 3), dtype=np.uint8)
                black_frame = cv2.putText(black_frame, "Initializing...", (50, 240), 
                                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
                result, buffer = cv2.imencode('.jpg', black_frame)
            else:
                logger.info("No frame available and detection not active")
                raise HTTPException(status_code=404, detail="No frame available")
        else:
            # Check if frame is valid
            if not isinstance(frame, np.ndarray):
                logger.error(f"Invalid frame type: {type(frame)}")
                raise HTTPException(status_code=500, detail="Invalid frame data")
            
            # Encode frame as JPEG
            result, buffer = cv2.imencode('.jpg', frame)
            
        if not result:
            logger.error("Failed to encode frame as JPEG")
            raise HTTPException(status_code=500, detail="Failed to encode frame")
            
        frame_bytes = buffer.tobytes()
        
        return StreamingResponse(
            io.BytesIO(frame_bytes),
            media_type="image/jpeg",
            headers={"Cache-Control": "no-cache, no-store, must-revalidate",
                    "Pragma": "no-cache",
                    "Expires": "0"}
        )
    except HTTPException:
        # Re-raise HTTP exceptions without modification
        raise
    except Exception as e:
        logger.error(f"Error getting current frame: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/current_detections")
async def get_current_detections():
    """Get the current object detections."""
    try:
        logger.debug("Getting current detections")
        frame, detections = detector.get_current_frame()
        if frame is None:
            logger.info("No frame available for detections")
            return {"detections": [], "frame_available": False}
        logger.debug(f"Returning {len(detections)} detections")
        return {"detections": detections, "frame_available": True}
    except Exception as e:
        logger.error(f"Error getting current detections: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/classes")
async def get_classes():
    """Get available object classes."""
    try:
        logger.info("Getting available classes")
        classes = detector.get_available_classes()
        return {"classes": classes}
    except Exception as e:
        logger.error(f"Error getting classes: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/test_audio")
async def test_audio(text: str = "Object detection system is ready"):
    """Test the audio announcement feature."""
    try:
        logger.info(f"Testing audio with text: {text}")
        detector.tts_engine.say(text)
        detector.tts_engine.runAndWait()
        return {"message": f"Audio test completed: {text}"}
    except Exception as e:
        logger.error(f"Error testing audio: {str(e)}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))