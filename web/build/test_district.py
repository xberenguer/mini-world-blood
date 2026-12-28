"""Data-free checks for the district preparation boundary."""
from email.utils import formatdate
import errno
import gzip
import hashlib
from http.client import IncompleteRead, RemoteDisconnected
import io
import os
from pathlib import Path
import socket
import ssl
import tempfile
import unittest
from unittest.mock import call, patch
from urllib.error import HTTPError, URLError

import district


class DistrictInputs(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(scratch.name)
        self.source = Path.cwd() / "input"
        self.source.mkdir()
        self.expected = hashlib.sha256(b"roof").hexdigest()

    @patch("district.fetch", side_effect=AssertionError("unexpected source fetch"))
    @patch("district.published")
    def test_only_explicit_published_district(self, restore, fetch):
        with patch.dict(os.environ, {"PUBLISHED_DISTRICT": "1"}, clear=True):
            with self.assertRaises(SystemExit):
                district.main()
            restore.assert_not_called()
            os.environ["DISTRICT"] = "1"
            district.main()
            restore.assert_called_once_with()

    @patch("district.download", side_effect=AssertionError("unexpected network"))
    def test_published_never_combines_with_local_inputs(self, download):
        for key in ("DISTRICT_INPUTS", "PBF"):
            with patch.dict(os.environ, {key: "local"}, clear=True):
                with self.assertRaisesRegex(SystemExit, "offline district"):
                    district.published()
        download.assert_not_called()

    @patch.dict(os.environ, {}, clear=True)
    @patch("district.download", side_effect=AssertionError("unexpected network"))
    def test_incomplete_public_set_is_rejected_before_download(self, download):
        with patch.dict(district.PUBLIC_MAPS, {}, clear=True):
            with self.assertRaisesRegex(SystemExit, "registry"):
                district.published()
        download.assert_not_called()

    @patch.dict(os.environ, {}, clear=True)
    def test_only_the_seven_registered_maps_reach_the_decoder(self):
        files = {"north", "south", "valley", "sun", "west", "summerlin", "northcast"}
        self.assertEqual(set(district.PUBLIC_MAPS), {f + ".bin" for f in files})
        archives = []

        def serve(name, url, size, digest):
            self.assertEqual(url, "https://xberenguer.github.io/mini-world-blood/" + name)
            self.assertEqual((size, digest), district.PUBLIC_MAPS[name[:-3]][1:])
            self.assertRegex(digest, r"^[a-f0-9]{64}$")
            archives.append(name)
            Path(name).write_bytes(gzip.compress(b"map"))

        with patch("district.download", side_effect=serve), patch("district.copy_checked") as check:
            district.published()
        self.assertCountEqual(archives, [f + ".bin.gz" for f in files])
        self.assertEqual(check.call_count, 7)
        for call_args in check.call_args_list:
            _, name, length, digest = call_args.args
            self.assertEqual(length, district.PUBLIC_MAPS[name][0])
            self.assertRegex(digest, r"^[a-f0-9]{64}$")

    @patch.dict(os.environ, {}, clear=True)
    def test_public_archive_still_requires_the_decoded_survey(self):
        def serve(name, *args):
            Path(name).write_bytes(gzip.compress(b"road"))

        with patch("district.download", side_effect=serve):
            with self.assertRaisesRegex(SystemExit, "Short district input"):
                district.published()

    def test_checks_size_and_content_before_consumption(self):
        for n, payload in enumerate((b"", b"roo", b"roof!", b"road")):
            name = f"input-{n}"
            with self.assertRaises(SystemExit):
                district.copy_checked(io.BytesIO(payload), name, 4, self.expected)
            self.assertLessEqual(Path(name).stat().st_size, 4)
        district.copy_checked(io.BytesIO(b"roof"), "good", 4, self.expected)
        self.assertEqual(Path("good").read_bytes(), b"roof")

    @patch("district.build_opener", side_effect=AssertionError("unexpected network"))
    def test_missing_local_input_never_triggers_download(self, opener):
        item = self.source / "tile"
        values = {"DISTRICT": "1", "DISTRICT_INPUTS": str(self.source)}
        with patch.dict(os.environ, values, clear=True):
            with self.assertRaises(SystemExit):
                district.fetch("tile", "unused", 4, self.expected)
            target = self.source / "source"
            target.write_bytes(b"roof")
            item.symlink_to(target)
            with self.assertRaises(SystemExit):
                district.fetch("tile", "unused", 4, self.expected)
            item.unlink()
            item.write_bytes(b"roof")
            district.fetch("tile", "unused", 4, self.expected)
        self.assertEqual(Path("tile").read_bytes(), b"roof")
        opener.assert_not_called()

    @patch("district.build_opener", side_effect=AssertionError("unexpected network"))
    def test_requires_explicit_complete_mode(self, opener):
        for values in ({}, {"DISTRICT": "0"}, {"DISTRICT": "1", "PBF": "/local"},
                       {"DISTRICT": "1", "DISTRICT_INPUTS": ""}):
            with patch.dict(os.environ, values, clear=True), self.assertRaises(SystemExit):
                district.main()
        opener.assert_not_called()
        with self.assertRaises(SystemExit):
            district.FixedSources().redirect_request(None, None, 302, "", {}, "https://example.org")


class Response(io.BytesIO):
    def __init__(self, data=b"roof", length=None, disconnect=None):
        super().__init__(data)
        self.headers = {} if length is None else {"Content-Length": length}
        self.disconnect = disconnect

    def read(self, n):
        if self.disconnect and self.tell():
            raise self.disconnect
        return super().read(n)


class DistrictDownloads(unittest.TestCase):
    url = "https://example.org/registered"
    expected = hashlib.sha256(b"roof").hexdigest()

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(scratch.name)
        self.target = Path("tile")
        env = patch.dict(os.environ, {}, clear=True)
        opener = patch("district.build_opener")
        sleep = patch("district.time.sleep")
        self.addCleanup(env.stop)
        self.addCleanup(opener.stop)
        self.addCleanup(sleep.stop)
        env.start()
        self.opener = opener.start()
        self.sleep = sleep.start()
        self.open = self.opener.return_value.open

    def fetch(self, *responses, url=None):
        self.open.side_effect = responses
        district.fetch(str(self.target), url or self.url, 4, self.expected)

    def status(self, code, delay=""):
        return HTTPError(self.url, code, "test", {"Retry-After": delay}, io.BytesIO())

    def test_same_pinned_get_after_unreachable_network_and_temporary_dns(self):
        self.fetch(URLError(OSError(errno.ENETUNREACH, "Network is unreachable")),
                   URLError(socket.gaierror(socket.EAI_AGAIN, "temporary")), Response())
        self.opener.assert_called_once_with(district.FixedSources)
        self.assertEqual(self.open.call_args_list, [call(self.url, timeout=120)] * 3)
        self.assertEqual(self.sleep.call_args_list, [call(2), call(4)])
        self.assertEqual(self.target.read_bytes(), b"roof")

    @patch("district.time.time", return_value=100)
    def test_server_hints_backoff_and_naip_spacing(self, _):
        errors = [self.status(429, "7"), self.status(503, formatdate(113, usegmt=True)),
                  self.status(502, "unknown")]
        self.fetch(*errors, Response(), url=district.NAIP + "?test")
        self.assertEqual(self.sleep.call_args_list, [call(2), call(7), call(13), call(8)])
        self.assertTrue(all(e.fp.closed for e in errors))
        self.assertEqual(self.target.read_bytes(), b"roof")

    def test_partial_responses_start_over_in_private_storage(self):
        streams = [Response(b"ro", "4"), Response(b"r", disconnect=RemoteDisconnected()),
                   Response(b"roo", disconnect=IncompleteRead(b"o")),
                   Response(b"r", disconnect=socket.timeout()), Response(length="4")]
        self.fetch(*streams)
        self.assertTrue(all(s.closed for s in streams))
        self.assertEqual(self.sleep.call_args_list, [call(2), call(4), call(8), call(16)])
        self.assertEqual(self.target.read_bytes(), b"roof")
        self.assertEqual(list(Path().iterdir()), [self.target])

    def test_repeated_short_reads_are_bounded_and_publish_nothing(self):
        with self.assertRaisesRegex(SystemExit, "Short district input"):
            self.fetch(*(Response(b"ro") for _ in range(5)))
        self.assertEqual(self.open.call_count, 5)
        self.assertEqual(self.sleep.call_count, 4)
        self.assertEqual(list(Path().iterdir()), [])

    @patch("district.time.monotonic", side_effect=[0, 239])
    def test_elapsed_budget_stops_retries(self, _):
        with self.assertRaises(TimeoutError):
            self.fetch(TimeoutError())
        self.sleep.assert_not_called()
        self.assertEqual(list(Path().iterdir()), [])

    def test_no_retry_or_output_on_permanent_failures_or_long_backoff(self):
        for failure in (self.status(404), self.status(403), self.status(429, "300"),
                        URLError(ssl.SSLCertVerificationError("untrusted")), ssl.SSLError("handshake"),
                        URLError(socket.gaierror(socket.EAI_NONAME, "not found")),
                        OSError(errno.ENOSPC, "disk full"), SystemExit("redirected")):
            with self.subTest(failure=failure), self.assertRaises(type(failure)):
                self.fetch(failure)
        self.sleep.assert_not_called()
        self.assertEqual(list(Path().iterdir()), [])

    def test_changed_length_extra_bytes_and_digest_mismatch_are_final(self):
        for stream in (Response(length="5"), Response(b"roof!"), Response(b"road")):
            with self.subTest(stream=stream), self.assertRaises(SystemExit):
                self.fetch(stream)
            self.assertTrue(stream.closed)
        self.sleep.assert_not_called()
        self.assertEqual(list(Path().iterdir()), [])

    def test_destination_is_never_replaced_even_if_created_during_fetch(self):
        self.target.symlink_to("absent")
        with self.assertRaises(FileExistsError):
            self.fetch(Response())
        self.open.assert_not_called()
        self.target.unlink()

        def raced(*args, **kwargs):
            self.target.write_bytes(b"existing")
            return Response()

        self.open.side_effect = raced
        with self.assertRaises(FileExistsError):
            district.fetch(str(self.target), self.url, 4, self.expected)
        self.assertEqual(self.target.read_bytes(), b"existing")
        self.assertEqual(list(Path().iterdir()), [self.target])
        self.sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
