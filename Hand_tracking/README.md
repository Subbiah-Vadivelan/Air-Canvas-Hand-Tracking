# AI-Based Virtual Air Drawing System

A real-time virtual drawing system that allows users to draw in the air using hand gestures.

## 🚀 Features
- **Touchless Drawing**: Draw on your screen using your index finger.
- **Gesture Control**: 
  - **1 Finger Up**: Drawing mode.
  - **2 Fingers Up**: Selection mode (to choose colors or clear canvas).
- **Multiple Colors**: Blue, Green, Red, and an Eraser.
- **Easy UI**: Hover over the UI buttons at the top to interact.

## 🛠️ Tech Stack
- Python
- OpenCV
- MediaPipe
- NumPy

## 📦 Installation

1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python air_canvas.py
   ```

## 🎮 How to Use
1. Position yourself in front of the webcam.
2. Hold up your **Index Finger** to start drawing.
3. Hold up both **Index and Middle Fingers** to move the pointer without drawing (Selection mode).
4. Use Selection mode to hover over the buttons at the top:
   - **CLEAR**: Resets the canvas.
   - **BLUE/GREEN/RED**: Switches drawing color.
   - **ERASER**: Switches to eraser mode.
5. Press **'q'** to exit the application.
