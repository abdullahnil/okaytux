"""Finds speech in the microphone, on this computer, and passes only that on to Claude Code."""
import collections
import fcntl
import os
import queue
import subprocess
import threading

import numpy
import onnxruntime

from .config import DATA

RATE = 16000
FRAME = 512  # samples, the size the model wants: 32 ms
SECONDS = FRAME / RATE
LEVELS = 3  # frames from one report of the loudness to the next: ten a second
SILENCE = bytes(FRAME * 2)
BEFORE = round(0.4 / SECONDS)  # frames kept from before speech is noticed, or the first syllable is lost
STARTS = 4  # frames of speech in a row; less is a click or a cough
LONGEST = round(60 / SECONDS)  # a radio in the room never pauses
END = object()


class Detector:
    """Silero VAD: how likely a frame is speech."""

    def __init__(self, file=DATA / "silero_vad.onnx"):
        options = onnxruntime.SessionOptions()
        options.inter_op_num_threads = options.intra_op_num_threads = 1
        self._model = onnxruntime.InferenceSession(str(file), options, providers=["CPUExecutionProvider"])
        self.reset()

    def reset(self):
        self._state = numpy.zeros((2, 1, 128), numpy.float32)
        self._context = numpy.zeros((1, 64), numpy.float32)

    def __call__(self, frame):
        samples = numpy.frombuffer(frame, numpy.int16).astype(numpy.float32)[None] / 32768
        samples = numpy.concatenate((self._context, samples), 1)
        self._context = samples[:, -64:]
        chance, self._state = self._model.run(None, {
            "input": samples, "state": self._state, "sr": numpy.array(RATE, numpy.int64)})
        return float(chance[0][0])


def loudness(frame):
    """0 for a silent room, 1 for a loud voice."""
    samples = numpy.frombuffer(frame, numpy.int16).astype(numpy.float32) / 32768
    decibels = 10 * numpy.log10(float(numpy.mean(samples ** 2)) + 1e-10)
    return round(float(min(1.0, max(0.0, (decibels + 50) / 35))), 2)


class Splitter:
    """Turns frames into sentences. feed() returns what to do with the audio: (event or None, frames to pass on)."""

    def __init__(self, detector, pause):
        self._detector = detector
        self._pause = max(1, round(pause / SECONDS))
        self.reset()

    def reset(self):
        self._detector.reset()
        self._recent = collections.deque(maxlen=BEFORE + STARTS)
        self._run = self._quiet = self._length = 0
        self.speaking = False

    def feed(self, frame):
        chance = self._detector(frame)
        if not self.speaking:
            self._recent.append(frame)
            self._run = self._run + 1 if chance >= 0.6 else 0
            if self._run < STARTS:
                return None, []
            self.speaking, self._quiet = True, 0
            return "start", list(self._recent)
        self._quiet = 0 if chance >= 0.35 else self._quiet + 1
        self._length += 1
        if self._quiet < self._pause and self._length < LONGEST:
            return None, [frame]
        self.reset()
        return "end", [frame]


class Relay:
    """A microphone that exists only for Claude Code and is silent unless speech is passed on."""

    def __init__(self, name, delivered):
        self.name = name
        self._delivered = delivered
        self._frames = queue.SimpleQueue()
        self.open = threading.Event()  # Claude Code is recording; until then the audio waits
        self._process = subprocess.Popen(
            ["pw-cat", "--playback", "--raw", "--format", "s16", "--rate", str(RATE), "--channels", "1",
             "--latency", "32ms", "--target", "0", "--properties",
             f'{{ media.class = Audio/Source node.name = "{name}" node.description = "OkayTux" '
             'priority.session = 1 priority.driver = 1 }', "-"],
            stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        # Otherwise two seconds of audio wait in the pipe.
        fcntl.fcntl(self._process.stdin, fcntl.F_SETPIPE_SZ, 4096)
        threading.Thread(target=self._run, daemon=True).start()

    def put(self, frame):
        self._frames.put(frame)

    def clear(self):
        while True:
            try:
                self._frames.get_nowait()
            except queue.Empty:
                return

    def _run(self):
        try:
            while True:
                frame = SILENCE
                if self.open.is_set():
                    try:
                        frame = self._frames.get_nowait()
                    except queue.Empty:
                        pass
                    if frame is END:
                        self.open.clear()
                        self._delivered()
                        frame = SILENCE
                self._process.stdin.write(frame)
                self._process.stdin.flush()
        except (OSError, ValueError):
            pass

    def close(self):
        self._process.terminate()


class Ears:
    """Listens to the microphone and calls on_event with 'start', 'end' or 'lost', and on_level with the loudness of speech."""

    def __init__(self, relay, on_event, on_level, pause, microphone=""):
        self._relay = relay
        self._on_event = on_event
        self._on_level = on_level
        self._splitter = Splitter(Detector(), pause)
        self._muted = False
        target = ["--target", microphone] if microphone else []
        self._process = subprocess.Popen(
            ["pw-record", "--raw", "--format", "s16", "--rate", str(RATE), "--channels", "1", "--latency", "32ms",
             *target, "--properties", '{ node.name = "okaytux-ears" node.description = "OkayTux" }', "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        threading.Thread(target=self._run, daemon=True).start()

    def mute(self, muted):
        """While a reply is read out, or it would be taken for speech."""
        self._muted = muted

    def _run(self):
        count = 0
        while len(frame := self._process.stdout.read(FRAME * 2)) == FRAME * 2:
            if self._muted:
                if self._splitter.speaking:
                    self._relay.put(END)
                    self._on_event("end")
                self._splitter.reset()
                continue
            event, frames = self._splitter.feed(frame)
            if event == "start":
                self._on_event("start")
            count += 1
            if self._splitter.speaking and count % LEVELS == 0:
                self._on_level(loudness(frame))
            for part in frames:
                self._relay.put(part)
            if event == "end":
                self._relay.put(END)
                self._on_event("end")
        self._on_event("lost")

    def close(self):
        self._process.terminate()
