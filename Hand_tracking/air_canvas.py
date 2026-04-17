import cv2
import numpy as np
import mediapipe as mp
import time

# Initialize MediaPipe Hand Detection
mp_hands = mp.solutions.hands
# Support 2 hands for clap detection
hands = mp_hands.Hands(
    static_image_mode=False, 
    max_num_hands=2, 
    min_detection_confidence=0.5, 
    min_tracking_confidence=0.5
)
mp_draw = mp.solutions.drawing_utils

# Constants for UI
colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (0, 255, 255)] # Blue, Green, Red, Yellow
color_index = 0
brush_thickness = 5
eraser_thickness = 50

# Canvas setup
canvas = None

# Variables for gestures
pt_prev = (0, 0)
last_clap_time = 0
clap_count = 0
CLAP_THRESHOLD = 50 # Distance between hands to consider as a clap
CLAP_COOLDOWN = 0.5 # Seconds between potential claps to count as two separate claps

def get_distance(p1, p2):
    return np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def is_fist(hand_landmarks, w, h):
    # Check if finger tips are close to the palm (MCP joints)
    # Tips: 8, 12, 16, 20
    # MCPs: 5, 9, 13, 17
    points = [8, 12, 16, 20]
    mcp_points = [5, 9, 13, 17]
    
    total_dist = 0
    for tip, mcp in zip(points, mcp_points):
        p_tip = (hand_landmarks.landmark[tip].x * w, hand_landmarks.landmark[tip].y * h)
        p_mcp = (hand_landmarks.landmark[mcp].x * w, hand_landmarks.landmark[mcp].y * h)
        total_dist += get_distance(p_tip, p_mcp)
    
    # If the average distance is small, it's likely a fist
    return (total_dist / 4) < 40

def draw_ui(img):
    # Header buttons
    cv2.rectangle(img, (40, 1), (140, 65), (122, 122, 122), -1)
    cv2.rectangle(img, (160, 1), (255, 65), colors[0], -1)
    cv2.rectangle(img, (275, 1), (370, 65), colors[1], -1)
    cv2.rectangle(img, (390, 1), (485, 65), colors[2], -1)
    cv2.rectangle(img, (505, 1), (600, 65), (255, 255, 255), -1)
    cv2.rectangle(img, (505, 1), (600, 65), (0, 0, 0), 2)
    
    cv2.putText(img, "CLEAR", (49, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, "BLUE", (185, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, "GREEN", (298, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, "RED", (420, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, "ERASE", (520, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2, cv2.LINE_AA)

cap = cv2.VideoCapture(0)

print("Starting Virtual Air Drawing System...")
print("Special Gestures:")
print(" - JOIN 5 FINGERS (FIST): Clear Entire Canvas")
    
while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape

    if canvas is None:
        canvas = np.zeros((h, w, 3), np.uint8)

    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    hand_centers = []

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            lm = hand_landmarks.landmark
            x8, y8 = int(lm[8].x * w), int(lm[8].y * h)
            x0, y0 = int(lm[0].x * w), int(lm[0].y * h) # Palm center (Wrist)
            hand_centers.append((x0, y0))
            
            # Gesture Checking
            if is_fist(hand_landmarks, w, h):
                canvas = np.zeros((h, w, 3), np.uint8)
                cv2.putText(frame, "Canvas Cleared!", (w//2 - 100, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
                continue

            # Finger state
            index_up = lm[8].y < lm[6].y
            middle_up = lm[12].y < lm[10].y
            
            # Selection Mode (Instant)
            if index_up and middle_up:
                pt_prev = (0, 0)
                cv2.circle(frame, (x8, y8), 15, (255, 255, 255), cv2.FILLED)
                
                # Instant Button Logic
                if y8 < 65:
                    if 40 < x8 < 140: # Clear
                        canvas = np.zeros((h, w, 3), np.uint8)
                    elif 160 < x8 < 255: color_index = 0
                    elif 275 < x8 < 370: color_index = 1
                    elif 390 < x8 < 485: color_index = 2
                    elif 505 < x8 < 600: color_index = -1
            
            # Drawing Mode
            elif index_up:
                draw_color = colors[color_index] if color_index != -1 else (0, 0, 0)
                cv2.circle(frame, (x8, y8), brush_thickness, draw_color, cv2.FILLED)
                
                if pt_prev == (0, 0):
                    pt_prev = (x8, y8)
                
                line_color = colors[color_index] if color_index != -1 else (0, 0, 0)
                thickness = brush_thickness if color_index != -1 else eraser_thickness
                cv2.line(canvas, pt_prev, (x8, y8), line_color, thickness)
                pt_prev = (x8, y8)
            else:
                pt_prev = (0, 0)

        # Visual Clap Detection Logic (if 2 hands are present)
        if len(hand_centers) == 2:
            dist = get_distance(hand_centers[0], hand_centers[1])
            if dist < CLAP_THRESHOLD:
                curr_time = time.time()
                if curr_time - last_clap_time > CLAP_COOLDOWN:
                    clap_count += 1
                    last_clap_time = curr_time
                    print(f"Clap detected! Count: {clap_count}")
                    
                    if clap_count >= 2:
                        print("Two claps detected. Closing...")
                        break
            elif time.time() - last_clap_time > 2.0:
                # Reset clap count if too much time passes between claps
                clap_count = 0

    # Merge
    canvas_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(canvas_gray, 20, 255, cv2.THRESH_BINARY_INV)
    mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    frame = cv2.bitwise_and(frame, mask)
    frame = cv2.add(frame, canvas)

    draw_ui(frame)
    cv2.imshow("Air Canvas", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
