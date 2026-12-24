"""Run against the test-only extension linked by check_evf.sh."""
import os
import socket
import threading
import unittest
from pathlib import Path

import edsdk.api as api

if Path(api.__file__).resolve() != Path(os.environ["EVF_TEST_MODULE"]).resolve():
    raise RuntimeError("Expected the mock extension")


class DownloadTest(unittest.TestCase):
    def test_download(self):
        # The stub cannot return successfully unless Python runs while it waits.
        native, peer = socket.socketpair()
        with native, peer:
            os.environ["EVF_TEST_FD"] = str(native.fileno())
            peer.settimeout(2)
            camera, image = api.EdsObject(), api.EdsObject()
            for reply in (b"+", b"-", b"+"):
                def answer(response=reply):
                    if peer.recv(1) == b"?":
                        peer.sendall(response)

                worker = threading.Thread(target=answer)
                worker.start()
                try:
                    if reply == b"-":
                        with self.assertRaisesRegex(api.EdsError, "INVALID_HANDLE"):
                            api.DownloadEvfImage(camera, image)
                    else:
                        self.assertIsNone(api.DownloadEvfImage(camera, image))
                finally:
                    worker.join(3)
                self.assertFalse(worker.is_alive())

            with self.assertRaises(ValueError):
                api.DownloadEvfImage(None, image)


if __name__ == "__main__":
    unittest.main()
