import cv2
from inference import get_model
import supervision as sv
import math
import platform

# Check if running on Raspberry Pi
IS_RASPBERRY_PI = platform.machine().startswith('arm') or platform.machine().startswith('aarch')

if IS_RASPBERRY_PI:
    import RPi.GPIO as GPIO  # Add GPIO library for motor control
    # Initialize GPIO for motor control
    GPIO.setmode(GPIO.BCM)
    print("Running on Raspberry Pi - GPIO enabled")
else:
    print("Running on PC - GPIO simulation mode (no actual motor control)")

# Define GPIO pins for L298N motor driver connections
# Front motors for direction
DIRECTION_MOTOR1_IN1 = 17  # Connected to OUT1 of driver1
DIRECTION_MOTOR1_IN2 = 18  # Connected to OUT2 of driver1
DIRECTION_MOTOR2_IN1 = 22  # Connected to OUT1 of driver2
DIRECTION_MOTOR2_IN2 = 23  # Connected to OUT2 of driver2

# Back motors for forward/backward movement
BACK_MOTOR1_IN3 = 24  # Connected to OUT4 of driver1
BACK_MOTOR1_IN4 = 25  # Connected to OUT3 of driver1
BACK_MOTOR2_IN3 = 27  # Connected to OUT4 of driver2
BACK_MOTOR2_IN4 = 5   # Connected to OUT3 of driver2

# Set up GPIO pins for all motors
if IS_RASPBERRY_PI:
    GPIO.setup([DIRECTION_MOTOR1_IN1, DIRECTION_MOTOR1_IN2, DIRECTION_MOTOR2_IN1, DIRECTION_MOTOR2_IN2,
                BACK_MOTOR1_IN3, BACK_MOTOR1_IN4, BACK_MOTOR2_IN3, BACK_MOTOR2_IN4], GPIO.OUT)
    print("GPIO pins configured for motor control")

# Load the garbage classification model
print("Loading garbage classification model...")
model = get_model(model_id="garbage-classification-3-tlsig/1")
print("Model loaded successfully!")

# Initialize the webcam
print("Initializing webcam...")
cap = cv2.VideoCapture(0)  # 0 is usually the default webcam

# Check if webcam opened successfully
if not cap.isOpened():
    print("Error: Could not open webcam")
    exit()
else:
    print("Webcam opened successfully!")
    print("Press 'q' to quit the program")
    print("-" * 50)

# Create supervision annotators
bounding_box_annotator = sv.BoxAnnotator()
label_annotator = sv.LabelAnnotator()

# Function to draw a full plus sign
def draw_full_plus(frame, x, y, width, height, color=(0, 255, 0), thickness=2):
    cv2.line(frame, (x - width // 2, y), (x + width // 2, y), color, thickness)  # Horizontal line
    cv2.line(frame, (x, y - height // 2), (x, y + height // 2), color, thickness)  # Vertical line

# Function to draw an arrow for movement direction
def draw_arrow(frame, command, color=(0, 255, 255), thickness=4):
    height, width, _ = frame.shape
    center_x, center_y = width // 2, height // 2

    if command == "move left":
        cv2.arrowedLine(frame, (center_x + 100, center_y), (center_x, center_y), color, thickness, tipLength=0.5)
    elif command == "move right":
        cv2.arrowedLine(frame, (center_x - 100, center_y), (center_x, center_y), color, thickness, tipLength=0.5)
    elif command == "move forward":
        cv2.arrowedLine(frame, (center_x, center_y + 100), (center_x, center_y), color, thickness, tipLength=0.5)

# Motor control functions
def move_forward():
    if IS_RASPBERRY_PI:
        GPIO.output(BACK_MOTOR1_IN3, GPIO.HIGH)
        GPIO.output(BACK_MOTOR1_IN4, GPIO.LOW)
        GPIO.output(BACK_MOTOR2_IN3, GPIO.HIGH)
        GPIO.output(BACK_MOTOR2_IN4, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR1_IN1, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR1_IN2, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR2_IN1, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR2_IN2, GPIO.LOW)
    print("[MOTOR] Moving forward")

def turn_left():
    if IS_RASPBERRY_PI:
        GPIO.output(DIRECTION_MOTOR1_IN1, GPIO.HIGH)
        GPIO.output(DIRECTION_MOTOR1_IN2, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR2_IN1, GPIO.HIGH)
        GPIO.output(DIRECTION_MOTOR2_IN2, GPIO.LOW)
        GPIO.output(BACK_MOTOR1_IN3, GPIO.LOW)
        GPIO.output(BACK_MOTOR1_IN4, GPIO.LOW)
        GPIO.output(BACK_MOTOR2_IN3, GPIO.LOW)
        GPIO.output(BACK_MOTOR2_IN4, GPIO.LOW)
    print("[MOTOR] Turning left")

def turn_right():
    if IS_RASPBERRY_PI:
        GPIO.output(DIRECTION_MOTOR1_IN1, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR1_IN2, GPIO.HIGH)
        GPIO.output(DIRECTION_MOTOR2_IN1, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR2_IN2, GPIO.HIGH)
        GPIO.output(BACK_MOTOR1_IN3, GPIO.LOW)
        GPIO.output(BACK_MOTOR1_IN4, GPIO.LOW)
        GPIO.output(BACK_MOTOR2_IN3, GPIO.LOW)
        GPIO.output(BACK_MOTOR2_IN4, GPIO.LOW)
    print("[MOTOR] Turning right")

def stop_motors():
    if IS_RASPBERRY_PI:
        GPIO.output(BACK_MOTOR1_IN3, GPIO.LOW)
        GPIO.output(BACK_MOTOR1_IN4, GPIO.LOW)
        GPIO.output(BACK_MOTOR2_IN3, GPIO.LOW)
        GPIO.output(BACK_MOTOR2_IN4, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR1_IN1, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR1_IN2, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR2_IN1, GPIO.LOW)
        GPIO.output(DIRECTION_MOTOR2_IN2, GPIO.LOW)
    print("[MOTOR] Stopped")

# Main loop
frame_count = 0
print("\nStarting detection loop...")
while True:
    # Capture frame from webcam
    ret, frame = cap.read()
    
    if not ret:
        print("Error: Could not read frame")
        break

    frame_count += 1
    
    # Print status every 30 frames (approximately once per second at 30fps)
    if frame_count % 30 == 0:
        print(f"\nFrame {frame_count}: Processing...")

    # Run inference on the frame
    results = model.infer(frame)[0]
    
    # Load the results into the supervision Detections API
    detections = sv.Detections.from_inference(results)

    # Get frame dimensions for the central plus sign
    height, width, _ = frame.shape
    center_x, center_y = width // 2, height // 2

    # Draw the central plus sign (covering the full screen)
    draw_full_plus(frame, center_x, center_y, width, height, color=(255, 255, 255), thickness=2)

    # Variables to track the closest detected object and display distance
    closest_distance = None
    closest_object = None
    command = None

    # Process detections to find the closest object
    if len(detections) > 0:
        print(f"  -> Detected {len(detections)} object(s)")
        for i in range(len(detections)):
            # Get bounding box coordinates
            x1, y1, x2, y2 = detections.xyxy[i]
            
            # Get class name and confidence if available
            if detections.class_id is not None and i < len(detections.class_id):
                class_id = detections.class_id[i]
                print(f"     Object {i+1}: Class ID {class_id}", end="")
            
            if detections.confidence is not None and i < len(detections.confidence):
                confidence = detections.confidence[i]
                print(f", Confidence: {confidence:.2%}", end="")
            
            print()  # New line after object info
            
            # Calculate center of bounding box
            bbox_center_x = (x1 + x2) / 2
            bbox_center_y = (y1 + y2) / 2
            bbox_width = x2 - x1
            bbox_height = y2 - y1

            # Draw a plus sign over the bounding box
            draw_full_plus(frame, int(bbox_center_x), int(bbox_center_y), 
                          int(bbox_width), int(bbox_height), color=(0, 255, 0), thickness=2)

            # Calculate the distance to the frame center
            distance = int(math.sqrt((center_x - bbox_center_x)**2 + (center_y - bbox_center_y)**2))

            # Update the closest object if this one is closer
            if closest_distance is None or distance < closest_distance:
                closest_distance = distance
                closest_object = (bbox_center_x, bbox_center_y)

    # Annotate the image with bounding boxes and labels
    annotated_frame = bounding_box_annotator.annotate(scene=frame, detections=detections)
    annotated_frame = label_annotator.annotate(scene=annotated_frame, detections=detections)

    # Display the distance to the closest object if one is detected
    if closest_distance is not None:
        print(f"  -> Closest object distance: {closest_distance}px from center")
        cv2.putText(annotated_frame, f"Distance: {closest_distance}px", (50, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    else:
        if frame_count % 30 == 0:
            print("  -> No objects detected")

    # Determine movement command if a closest object is identified
    if closest_object:
        object_x, object_y = closest_object
        if abs(center_x - object_x) < 10:  # Tolerance for alignment
            command = "move forward"
        elif center_x > object_x:
            command = "move left"
        else:
            command = "move right"

    # Print and display the movement command if one is determined
    if command:
        print(f"  -> Command: {command.upper()}")
        cv2.putText(annotated_frame, command, (50, 100), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        draw_arrow(annotated_frame, command)  # Draw the directional arrow

        # Call motor control functions based on command
        if command == "move forward":
            move_forward()
        elif command == "move left":
            turn_left()
        elif command == "move right":
            turn_right()
    else:
        # Stop motors if no object detected
        if closest_distance is None and frame_count % 30 == 0:
            stop_motors()

    # Display the annotated frame
    cv2.imshow("Webcam Garbage Detection", annotated_frame)

    # Press 'q' to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release the webcam and close the window
print("\nShutting down...")
cap.release()
cv2.destroyAllWindows()
print("Webcam released and windows closed")

# Clean up GPIO
if IS_RASPBERRY_PI:
    GPIO.cleanup()
    print("GPIO cleaned up")
    
print("Program terminated successfully")
