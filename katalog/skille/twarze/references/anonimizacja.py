import cv2, time
from facexlib.detection import init_detection_model
t = time.time()
det = init_detection_model("retinaface_resnet50", half=False, device="cpu",
                           model_rootpath="/danaco-nexus/danaco-programs/modele/twarze")
import torch
img = cv2.imread("grupa.png")
with torch.no_grad():                       # bez tego: "Can't call numpy() on Tensor that requires grad"
    boxy = det.detect_faces(img, 0.97)          # [x1, y1, x2, y2, pewność, 5 punktów]
print("twarzy:", len(boxy), "czas", round(time.time() - t, 2), "s")
for b in boxy:
    x1, y1, x2, y2 = [max(0, int(v)) for v in b[:4]]
    print(" ramka", (x1, y1, x2, y2), "pewność", round(float(b[4]), 3))
    roi = img[y1:y2, x1:x2]
    img[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (0, 0), sigmaX=max(8, (x2 - x1) // 6))
cv2.imwrite("grupa_anonim.png", img)
