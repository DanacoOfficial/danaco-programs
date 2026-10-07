import srt
import datetime as dt
subs = [
    srt.Subtitle(index=1, start=dt.timedelta(seconds=0), end=dt.timedelta(seconds=2), content="Witaj"),
    srt.Subtitle(index=2, start=dt.timedelta(seconds=2), end=dt.timedelta(seconds=4), content="świecie"),
]
out = srt.compose(subs)
with open("test.srt", "w") as f:
    f.write(out)
print(out)
