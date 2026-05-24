import asyncio
import threading
from pathlib import Path
from types import SimpleNamespace

from pktai_tui.services import capture


def test_get_or_create_event_loop_sets_loop_in_worker_thread():
    results = []

    def worker():
        loop, should_close = capture._get_or_create_event_loop()
        try:
            current_loop = asyncio.get_event_loop_policy().get_event_loop()
            results.append((should_close, current_loop is loop, loop.is_closed()))
        finally:
            capture._close_owned_event_loop(loop)
            results.append(("closed", loop.is_closed()))

    thread = threading.Thread(target=worker)
    thread.start()
    thread.join()

    assert results == [(True, True, False), ("closed", True)]


def test_parse_capture_passes_event_loop_to_pyshark(monkeypatch):
    loop = asyncio.new_event_loop()
    captures = []

    class FakeFileCapture:
        def __init__(self, path, keep_packets, eventloop):
            self.path = path
            self.keep_packets = keep_packets
            self.eventloop = eventloop
            self.closed = False
            captures.append(self)

        def __iter__(self):
            return iter(())

        def close(self):
            self.closed = True

    monkeypatch.setattr(capture, "_get_or_create_event_loop", lambda: (loop, True))
    monkeypatch.setattr(capture, "pyshark", SimpleNamespace(FileCapture=FakeFileCapture))

    capture.parse_capture(Path("capture.pcap"), emit=lambda *args: None)

    assert captures[0].path == "capture.pcap"
    assert captures[0].keep_packets is False
    assert captures[0].eventloop is loop
    assert captures[0].closed is True
    assert loop.is_closed()
