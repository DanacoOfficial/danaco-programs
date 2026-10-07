import av
# make a tiny video via av itself
container = av.open("mini.mp4", mode="w")
stream = container.add_stream("libx264", rate=10)
stream.width = 64
stream.height = 64
stream.pix_fmt = "yuv420p"
import numpy as np
for i in range(10):
    frame = av.VideoFrame.from_ndarray(np.full((64,64,3), i*25, dtype="uint8"), format="rgb24")
    for packet in stream.encode(frame):
        container.mux(packet)
for packet in stream.encode():
    container.mux(packet)
container.close()
print("napisano mini.mp4")

# probe it back
c2 = av.open("mini.mp4")
print("stream:", c2.streams.video[0].width, c2.streams.video[0].height, c2.streams.video[0].average_rate)
