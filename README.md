# Real-time Object Detection Dashboard

A real-time object detection application using computer vision and machine learning with a web-based dashboard and audio announcements.

## Features

- Real-time object detection using YOLOv8
- Live camera feed visualization
- Interactive dashboard with detection statistics
- Audio announcements for detected objects
- Detection history tracking
- Support for multiple object classes
- FastAPI backend with asynchronous operations
- Responsive web interface
- Robust error handling and logging

## Technologies Used

- **FastAPI**: High performance Python web framework
- **YOLOv8**: State-of-the-art object detection model
- **OpenCV**: Computer vision library for camera handling
- **Ultralytics**: Python package for YOLOv8 implementation
- **pyttsx3**: Text-to-speech library for audio announcements
- **Bootstrap 5**: Frontend framework for responsive design
- **JavaScript**: Client-side interactivity

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd object-detection-dashboard
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the FastAPI server:
   ```bash
   python main.py
   ```

2. Open your browser and navigate to `http://localhost:8001`

3. Click on "Go to Dashboard"

4. Click "Start Camera" to begin capturing video from your webcam

5. Click "Start Detection" to enable object detection

6. View real-time detections on the video feed and statistics

7. Audio announcements will automatically play when new objects are detected

8. Use the "Test Audio" button to verify the audio system is working

## Testing

To test the object detection module independently, run:
```bash
python test_detection.py
```

This will test the camera access, object detection functionality, and audio announcements without the web interface.

If you encounter camera issues, try:
- Ensuring no other applications are using your webcam
- Checking your system's camera privacy settings
- Trying a different camera index (0, 1, 2, etc.)

You can also test camera access directly with:
```bash
python test_camera.py
```

## API Endpoints

- `GET /` - Home page
- `GET /dashboard` - Dashboard page
- `POST /api/start_camera` - Start camera feed
- `POST /api/start_detection` - Start object detection
- `POST /api/stop_camera` - Stop camera feed
- `POST /api/test_audio` - Test audio announcement
- `GET /api/current_frame` - Get current camera frame with detections
- `GET /api/current_detections` - Get current object detections
- `GET /api/classes` - Get available object classes

## Project Structure

```
object-detection-dashboard/
├── main.py                 # Application entry point
├── api.py                  # API routes with error handling
├── object_detection.py     # Object detection logic
├── test_detection.py       # Test script for object detection
├── test_camera.py          # Camera testing script
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── templates/              # HTML templates
│   ├── base.html
│   ├── index.html
│   └── dashboard.html
└── static/                 # Static files
    ├── css/
    │   └── style.css
    ├── js/
    │   └── main.js
    └── images/
```

## System Architecture

```mermaid
graph TB
    A[Web Browser] --> B[FastAPI Server]
    B --> C[Object Detection Module]
    C --> D[YOLOv8 Model]
    C --> E[OpenCV Camera Interface]
    C --> F[Audio Generation]
    B --> G[HTML Templates]
    B --> H[Static Files]
    C --> I[Real-time Processing]
    I --> J[Frame Processing]
    I --> K[Object Detection]
    I --> L[Result Visualization]
    I --> M[Audio Announcements]
```

## How It Works

1. The application uses OpenCV to capture video from your webcam
2. YOLOv8 model processes each frame to detect objects
3. Detected objects are highlighted with bounding boxes and labels
4. Audio announcements are generated for newly detected objects
5. The processed video feed is streamed to the web interface
6. Detection statistics are updated in real-time on the dashboard
7. Detection history is tracked and displayed

## Audio Features

- Automatic audio announcements when new objects are detected
- Cooldown period to prevent excessive announcements
- Test audio button to verify functionality
- Customizable speech rate and voice properties

## Dashboard Features

- **Live Camera Feed**: Real-time video stream with object detection overlay
- **Detection Stats**: Real-time statistics including total detections, unique objects, and average confidence
- **Detected Objects**: Current objects detected in the frame with confidence scores
- **Detection History**: Timeline of all detected objects with timestamps

## Error Handling

The application includes comprehensive error handling:
- Detailed logging of all errors and exceptions
- Graceful handling of camera access issues
- Proper management of frame processing errors
- HTTP exception handling for API endpoints
- Client-side error handling for network issues

## Customization

You can customize the object detection by:

1. Changing the YOLO model (in [object_detection.py](object_detection.py)):
   ```python
   # Use different YOLO models:
   # yolov8n.pt  - Nano model (fastest)
   # yolov8s.pt  - Small model
   # yolov8m.pt  - Medium model
   # yolov8l.pt  - Large model
   # yolov8x.pt  - Extra large model (most accurate)
   detector = ObjectDetector("yolov8s.pt")
   ```

2. Adjusting detection parameters in [object_detection.py](object_detection.py)

3. Modifying audio settings:
   ```python
   # Set speech rate (words per minute)
   detector.tts_engine.setProperty('rate', 150)
   
   # Set volume level (0.0 to 1.0)
   detector.tts_engine.setProperty('volume', 0.9)
   ```

## Troubleshooting

- If the camera doesn't start, ensure your webcam is properly connected and not in use by another application
- If detections are slow, try using a smaller YOLO model (yolov8n.pt)
- If audio isn't working, check your system's audio settings and speakers
- If you encounter CUDA errors, ensure you have compatible GPU drivers or use CPU-only mode
- If you see 500 Internal Server Errors, check the server logs for detailed error information
- If the live feed is not updating, try refreshing the page or restarting the camera
- If you see "No frame available" errors, ensure the camera is properly initialized

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.