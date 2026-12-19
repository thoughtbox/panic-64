"""Record the PAL harness' bitmap and hardware sprite output, using only controls."""

import gi

gi.require_version("Gst", "1.0")
from gi.repository import Gst
from machine import Machine, root
import re

Gst.init(None)


def frames():
    game = Machine()
    game.run("menu")
    title = game.render()
    for _ in range(60):
        yield title
    game.joy = 16
    game.run("startGame")
    game.joy = 0
    game.run("gameLoop")
    # Each pair of frames includes one player step. Cross the ridge, take
    # both ladders to the rope, return and grapple over the cave entrance.
    controls = ".18r189u65r159u26r69u33l13u33r24.12l44.34l33d27l175.34r61f1.12u1r7d1.1r6.29l25.26"
    for k, n in re.findall(r"(.)(\d+)", controls):
        for _ in range(int(n)):
            joy = {"l": 4, "r": 8, "d": 2, "u": 1, "f": 16, ".": 0}[k]
            game.frame(joy)
            game.frame(0 if k == "f" else joy)
            yield game.render()
    assert game["playerScreen"] == 12 and game["playerInventory"] & 1


def finish(pipe):
    msg = pipe.get_bus().timed_pop_filtered(
        60 * Gst.SECOND, Gst.MessageType.EOS | Gst.MessageType.ERROR
    )
    pipe.set_state(Gst.State.NULL)
    if not msg:
        raise TimeoutError("GStreamer")
    if msg.type == Gst.MessageType.ERROR:
        raise RuntimeError(msg.parse_error())


path = root / "gameplay.mp4"
pipe = Gst.parse_launch(
    f"appsrc name=source format=time block=true caps=video/x-raw,format=RGB,width=640,height=400,framerate=25/1 ! videoconvert ! video/x-raw,format=I420 ! x264enc speed-preset=fast quantizer=15 pass=qual ! h264parse ! mp4mux faststart=true ! filesink location={path}"
)
source = pipe.get_by_name("source")
pipe.set_state(Gst.State.PLAYING)
for i, im in enumerate(frames()):
    buf = Gst.Buffer.new_wrapped(im.tobytes())
    buf.pts = i * Gst.SECOND // 25
    buf.duration = Gst.SECOND // 25
    assert source.emit("push-buffer", buf) == Gst.FlowReturn.OK
source.emit("end-of-stream")
finish(pipe)
pipe = Gst.parse_launch(
    f"filesrc location={path} ! qtdemux ! h264parse ! avdec_h264 ! fakesink name=sink signal-handoffs=true sync=false"
)
decoded = 0


def count(*args):
    global decoded
    decoded += 1


pipe.get_by_name("sink").connect("handoff", count)
pipe.set_state(Gst.State.PLAYING)
finish(pipe)
assert decoded == i + 1
print(path, decoded, "decoded frames", decoded / 25, "seconds")
