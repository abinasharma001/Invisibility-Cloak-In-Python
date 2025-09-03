import cv2
import numpy as np
import time
import tkinter as tk
from threading import Thread

# Default cloak color
selected_color = "blue"

# HSV ranges for different cloak colors
color_ranges = {
    "blue": ([100, 40, 40], [140, 255, 255]),
    "red": ([0, 120, 70], [10, 255, 255]),
    "green": ([40, 40, 40], [90, 255, 255])
}

def set_color(color):
    global selected_color
    selected_color = color
    print(f"✅ Cloak color set to: {color}")

# Build simple GUI for color selection
def start_gui():
    root = tk.Tk()
    root.title("Cloak Color Selection")
    root.geometry("300x200")

    tk.Label(root, text="Select Cloak Color:", font=("Arial", 14)).pack(pady=10)

    tk.Button(root, text="Blue", width=15, command=lambda: set_color("blue")).pack(pady=5)
    tk.Button(root, text="Red", width=15, command=lambda: set_color("red")).pack(pady=5)
    tk.Button(root, text="Green", width=15, command=lambda: set_color("green")).pack(pady=5)

    root.mainloop()

# Run GUI in a separate thread
Thread(target=start_gui, daemon=True).start()

# Initialize webcam
cap = cv2.VideoCapture(0)
time.sleep(2)

# Capture background
for i in range(60):
    ret, background = cap.read()
background = np.flip(background, axis=1)

print("Background captured! Open GUI to select cloak color.")
print("Press 'q' to quit")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = np.flip(frame, axis=1)

    # Convert to HSV
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Get selected color range
    lower, upper = color_ranges[selected_color]
    lower = np.array(lower)
    upper = np.array(upper)

    # Mask for cloak
    mask1 = cv2.inRange(hsv, lower, upper)

    # Refine mask (remove noise)
    mask1 = cv2.morphologyEx(mask1, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mask1 = cv2.morphologyEx(mask1, cv2.MORPH_DILATE, np.ones((3, 3), np.uint8))

    # Inverse mask
    mask2 = cv2.bitwise_not(mask1)

    # Extract cloak and rest of frame
    res1 = cv2.bitwise_and(background, background, mask=mask1)
    res2 = cv2.bitwise_and(frame, frame, mask=mask2)
    final_output = cv2.addWeighted(res1, 1, res2, 1, 0)

    cv2.imshow("Invisibility Cloak", final_output)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
