# 🌊 AI-Powered USV for Autonomous Water Waste Collection

An AI-driven **Unmanned Surface Vehicle (USV)** designed to detect, track, and navigate toward floating waste in water bodies using real-time computer vision and autonomous motor control.

---

## 📌 Project Overview

Water pollution caused by floating waste such as plastic bottles, covers, and debris is a major environmental concern. Manual collection is inefficient, time-consuming, and costly.

This project presents an **autonomous water waste collection system** that integrates:

* Real-time garbage detection using AI
* Vision-based navigation
* Autonomous motor control
* Raspberry Pi edge processing

The vehicle detects floating waste, aligns itself, and moves toward the target for collection.

---

## 🎯 Objectives

* Detect floating waste using computer vision
* Navigate autonomously toward detected garbage
* Minimize manual intervention
* Provide a scalable smart-cleanup solution for lakes, rivers, and ponds

---

## 🧠 System Architecture

```
Camera → AI Detection → Target Selection → Navigation Logic → Motor Driver → USV Movement
```

### Workflow

1. Camera captures live video feed
2. AI model detects garbage objects
3. Closest object is identified
4. Direction decision is computed
5. Motor driver actuates thrusters
6. USV moves toward the waste

---

## 🛠️ Hardware Requirements

* Raspberry Pi (3/4/5)
* USB Camera / Pi Camera
* L298N Motor Driver
* DC Motors / Thrusters
* Boat Chassis / Floating Platform
* Battery Pack
* Jumper Wires

---

## 💻 Software Requirements

* Python 3.8+
* OpenCV
* Supervision Library
* Inference SDK (Roboflow)
* RPi.GPIO (Raspberry Pi only)

---

## 📦 Installation

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Matrix7043/Pi.git
cd Pi
```

### 2️⃣ Install Dependencies

Using pip:

```bash
pip install opencv-python supervision inference
```

Or using uv (if configured):

```bash
uv sync
```

---

## ▶️ Running the Project

```bash
python main.py
```

* Press **Q** to quit the program
* Webcam window will display detections and navigation arrows

---

## 🤖 AI Model

The system uses a trained garbage detection model:

```
garbage-classification-3-tlsig/1
```

Capabilities:

* Detects floating waste
* Returns bounding boxes
* Provides confidence scores

---

## ⚙️ Motor Control Logic

| Object Position | Command      |
| --------------- | ------------ |
| Center aligned  | Move Forward |
| Left of center  | Turn Left    |
| Right of center | Turn Right   |
| No detection    | Stop         |

Navigation is based on the object’s distance from the frame center.

---

## 🖥️ Visualization Features

* Bounding box detection
* Class labels
* Confidence scores
* Object crosshair
* Center alignment guide
* Direction arrows
* Distance display

---

## 🔒 Platform Compatibility

The script auto-detects runtime environment:

* **PC Mode** → Simulation (no motor control)
* **Raspberry Pi Mode** → GPIO enabled

```python
IS_RASPBERRY_PI = platform.machine().startswith('arm')
```

---

## 📊 Applications

* Lake cleanup automation
* River waste management
* Marina maintenance
* Smart city water monitoring
* Environmental robotics research

---

## 🚀 Future Enhancements

* Depth estimation for distance accuracy
* PID-based steering control
* Obstacle avoidance sensors
* GPS waypoint navigation
* Autonomous waste collection mechanism
* IoT dashboard integration

---