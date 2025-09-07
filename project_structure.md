# Project Structure Diagram

```mermaid
graph TD
    A[User Interface] --> B[FastAPI Server]
    B --> C[API Routes]
    C --> D[Object Detection Module]
    D --> E[YOLOv8 Model]
    D --> F[OpenCV Camera]
    B --> G[HTML Templates]
    B --> H[Static Assets]
    
    I[Real-time Processing] --> J[Frame Capture]
    I --> K[Object Detection]
    I --> L[Result Visualization]
    
    M[Dashboard] --> N[Live Video Feed]
    M --> O[Detection Statistics]
    M --> P[Object Tracking]
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style M fill:#e8f5e8
    style I fill:#fff3e0
```