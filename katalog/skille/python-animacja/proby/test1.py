import numpy as np
from PIL import Image
arr = (np.random.rand(64,64,3)*255).astype('uint8')
Image.fromarray(arr).save("test_numpy_pil.png")
print("OK", arr.shape, arr.dtype)
