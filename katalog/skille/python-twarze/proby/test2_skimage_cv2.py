import numpy as np
from skimage import filters, data
import cv2

img = data.camera()  # standardowy obraz testowy scikit-image, domena publiczna
edges = filters.sobel(img)
print("skimage sobel:", edges.shape, edges.dtype, float(edges.max()))

img_cv = cv2.cvtColor(np.stack([img]*3, axis=-1), cv2.COLOR_RGB2BGR)
cv2.imwrite("kamera_cv2.png", img_cv)
print("opencv zapis:", img_cv.shape)
