"""Foreground-only San Pedro Bay receiver. Read a trusted operator pipe, never a network."""
import argparse
import csv
import datetime as dt
import os
from pathlib import Path
import sys
import tempfile
import time

if __package__:
    from .port_observations import elements, pack, plausible, sample, utc, water
else:
    from port_observations import elements, pack, plausible, sample, utc, water


FIELDS = "key,base_date_time,longitude,latitude,sog,cog,heading,vessel_type,status,length,width".split(",")
MAX_TRACKS = 512


class Radio:
    """Join Class A (5 + 1/2/3) and B (24B + 18 or 19) data in memory."""

    def __init__(self):
        import pyais
        self.decoder = pyais
        self.fragments = {}
        self.equipment = {}

    def decode(self, sentence, now):
        # Bare NMEA is valid only directly from a local live receiver.
        # A timestamped gateway may prefix each sentence with UTC and tab.
        stamp = now
        if "\t" in sentence:
            at, sentence = sentence.split("\t", 1)
            stamp = utc(at)
            if not 0 <= now-stamp <= 20:
                return None
        if len(sentence) > 100 or not sentence.startswith("!AIVDM,"):
            return None
        first, count, number, sequence, channel, payload, end = sentence.split(",")
        if channel not in ("A", "B", "") or len(sequence) > 1 or len(end) != 4 or end[1] != "*":
            return None
        parts = [sentence]
        if count == "2":
            group = (sequence, channel)
            if number == "1":
                self.fragments[group] = stamp, sentence
                return None
            earlier = self.fragments.pop(group, None)
            if not earlier or number != "2" or not 0 <= stamp-earlier[0] <= 5:
                return None
            parts.insert(0, earlier[1])
        elif count != "1" or number != "1":
            return None
        try:
            msg = self.decoder.decode(*parts, error_if_checksum_invalid=True)
        except (self.decoder.exceptions.AISBaseException, ValueError, IndexError, TypeError, OverflowError):
            return None
        key = msg.mmsi
        if not 0 < key <= 999999999:
            return None
        # Part A carries only a name. Never retain that text. A type 24
        # auxiliary can carry its mother ship's identity instead of size.
        if msg.msg_type == 24 and (msg.partno != 1 or key // 10000000 == 98):
            return None
        if msg.msg_type in (5, 19, 24):
            self.equipment = {k: v for k, v in self.equipment.items() if 0 <= now-v[0] < 900}
            if key not in self.equipment and len(self.equipment) >= MAX_TRACKS:
                return None
            if key in self.equipment and stamp < self.equipment[key][0]:
                return None
            size = msg.to_bow + msg.to_stern
            beam = msg.to_port + msg.to_starboard
            if not 4 <= size <= 430 or not 1.2 <= beam <= min(75, size * 0.6):
                return None
            self.equipment[key] = stamp, int(msg.ship_type), size, beam, msg.msg_type != 5
            if msg.msg_type != 19:
                return None
        if msg.msg_type not in (1, 2, 3, 18, 19) or key not in self.equipment or not 0 <= msg.second < 60:
            return None
        received, code, size, beam, class_b = self.equipment[key]
        if class_b != (msg.msg_type in (18, 19)) or not 0 <= stamp-received < 900:
            return None
        # The position transmits UTC seconds without a date. Honor the receiver's
        # date, reject unavailable seconds, and bound even that short offset.
        stamp -= (stamp-msg.second) % 60
        if now-stamp > 20:
            return None
        position = dict(vessel_type=code, length=size, width=beam, latitude=msg.lat, longitude=msg.lon,
                        base_date_time=dt.datetime.fromtimestamp(stamp, dt.timezone.utc).isoformat(),
                        sog=msg.speed, cog=str(msg.course), heading=str(msg.heading),
                        status="" if class_b else str(int(msg.status)))
        return key, sample(position)


class Receiver:
    def __init__(self, sea, radio=None):
        self.sea = sea
        self.radio = radio
        self.positions = {}
        self.latest = 0

    def feed(self, line, now):
        if len(line) > 2048 or now < self.latest:
            return False
        try:
            if self.radio:
                result = self.radio.decode(line.strip(), now)
                if not result:
                    return False
                key, position = result
            else:
                row = dict(zip(FIELDS, next(csv.reader([line], strict=True)), strict=True))
                key = row["key"]
                if not key or len(key) > 64:
                    return False
                position = sample(row)
        except (ValueError, TypeError, IndexError, KeyError, OverflowError, csv.Error, StopIteration):
            return False
        if not position or not 0 <= now-position.time <= 20:
            return False
        self.latest = now
        self.positions = {k: v for k, v in self.positions.items() if 0 <= now-v.time < 30}
        prior = self.positions.get(key)
        if prior and not plausible(prior, position, self.sea):
            return False
        if not prior and len(self.positions) >= MAX_TRACKS:
            return False
        self.positions[key] = position
        return True

    def snapshot(self, now):
        try:
            return pack(([v] for v in self.positions.values()), self.sea, now, True, verbose=False)
        except ValueError:
            return None


class Sidecar:
    """Use atomic replacement and never adopt a pre-existing snapshot."""

    def __init__(self, directory):
        self.path = directory.resolve() / "port-current.bin"
        if self.path.is_relative_to(Path(__file__).resolve().parents[2]):
            raise ValueError("Use a private runtime directory outside the checkout")
        self.owned = None
        if self.identity() is not None:
            raise FileExistsError("Refusing to replace an existing receiver file")

    def identity(self):
        try:
            s = self.path.lstat()
        except FileNotFoundError:
            return None
        return s.st_dev, s.st_ino, s.st_mtime_ns

    def write(self, data):
        with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as f:
            name = Path(f.name)
            try:
                f.write(data)
                f.flush()
                s = os.fstat(f.fileno())
                if self.owned is None:
                    os.link(name, self.path)
                else:
                    if self.identity() != self.owned:
                        raise FileExistsError("Receiver file ownership changed")
                    os.replace(name, self.path)
                self.owned = s.st_dev, s.st_ino, s.st_mtime_ns
            finally:
                name.unlink(missing_ok=True)

    def close(self):
        if self.owned is not None and self.owned == self.identity():
            self.path.unlink()
        self.owned = None


def run(stream, receiver, writer, clock=time.time):
    next_write = 0
    try:
        while line := stream.readline(2049):
            if len(line) > 2048:
                while not line.endswith("\n") and (line := stream.readline(2049)):
                    pass
                continue
            now = int(clock())
            if receiver.feed(line, now) and now >= next_write:
                data = receiver.snapshot(now)
                if data:
                    writer.write(data)
                    next_write = now+1
    finally:
        writer.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survey", type=Path)
    parser.add_argument("runtime", type=Path)
    parser.add_argument("--live-nmea", action="store_true", help="Only for a directly connected live AIS receiver")
    args = parser.parse_args()
    reader = Receiver(water(elements(args.survey)), Radio() if args.live_nmea else None)
    try:
        run(sys.stdin, reader, Sidecar(args.runtime))
    except KeyboardInterrupt:
        pass
