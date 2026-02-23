import argparse
import cv2
import math

def dist(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True, help="Path to your image")
    parser.add_argument("--ref_cm", type=float, required=True, help="Reference object height in cm (e.g., 26.7)")
    parser.add_argument("--out", default="height_output.png", help="Output image name")
    args = parser.parse_args()

    img = cv2.imread(args.image)
    if img is None:
        raise FileNotFoundError("Could not read image")

    # ---- Resize image to fit screen height/width (keeps full body visible) ----
    h, w = img.shape[:2]

    
    MAX_H = 500  
    MAX_W = 900   

    scale = min(MAX_W / w, MAX_H / h, 1.0)   # keep aspect ratio
    new_w = int(w * scale)
    new_h = int(h * scale)

    img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

    pts = []

    win = "Height Estimation (OpenCV only)"
    cv2.namedWindow(win, cv2.WINDOW_AUTOSIZE)

    def mouse_callback(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            if len(pts) < 4:
                pts.append((x, y))
                print("Clicked:", x, y)

    cv2.setMouseCallback(win, mouse_callback)

   
    instructions=["click on the 4 points"]

    while True:
        display = img.copy()

        y0 = 30
        for line in instructions:
            cv2.putText(display, line, (20, y0),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
            y0 += 25

        # draw clicked points
        for i, p in enumerate(pts):
            cv2.circle(display, p, 6, (0,0,255), -1)
            cv2.putText(display, str(i+1), (p[0]+8, p[1]-8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

        # draw lines and calculate
        if len(pts) >= 2:
            cv2.line(display, pts[0], pts[1], (0,255,255), 2)
            person_px = dist(pts[0], pts[1])
            cv2.putText(display, f"Person px: {person_px:.1f}",
                        (20, y0+10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)

        if len(pts) == 4:
            cv2.line(display, pts[2], pts[3], (255,0,0), 2)
            ref_px = dist(pts[2], pts[3])
            height_cm = (person_px / ref_px) * args.ref_cm
            height_in = height_cm / 2.54

            cv2.putText(display,
                        f"Estimated Height: {height_cm:.1f} cm ({height_in:.1f} in)",
                        (20, y0+40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

        cv2.imshow(win, display)
        key = cv2.waitKey(20) & 0xFF

        if key == 27:  # ESC
            break

        if key in (ord('r'), ord('R')):
            pts.clear()

        if key == 13 and len(pts) == 4:  # ENTER
            out = img.copy()
            cv2.line(out, pts[0], pts[1], (0,255,255), 3)
            cv2.line(out, pts[2], pts[3], (255,0,0), 3)
            cv2.imwrite(args.out, out)
            print("\nSaved:", args.out)
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()