"""Synthetic pin and bounded-reader checks. Does not call fetch or open ranges."""
import hashlib
import unittest
if __package__:
    from . import outer_source as src
else:
    import outer_source as src


class Pins(unittest.TestCase):
    def test_size_and_content(self):
        data = b'pin'
        spec = (100, 3, hashlib.sha256(data).hexdigest())
        self.assertEqual(src.verified(data, spec), data)
        for bad in (b'pi', b'pin!', b'pIn'):
            with self.assertRaises(ValueError):
                src.verified(bad, spec)

    def test_complete_unique_manifest(self):
        class FakePath:
            def __init__(self, path):
                pass

            def with_name(self, name):
                return self

            def read_text(self):
                return text

        original = src.Path
        self.addCleanup(setattr, src, 'Path', original)
        src.Path = FakePath
        keys = [(part, str(k)) for part, (_, size, groups) in src.PARTS.items()
                for k in ('tail', 'meta', *groups)]
        rows = [f'{p} {k} {4+8*i} 8 '+('a'*64) for i,(p,k) in enumerate(keys)]
        text = '\n'.join(rows)
        self.assertEqual(set(src.regions()), set(keys))
        for invalid in (rows[1:], rows+rows[:1], [rows[0][:-1]]+rows[1:],
                        [rows[0].replace(' 4 8 ', ' 3 8 ')]+rows[1:],
                        [rows[0].replace(' 4 8 ', ' 4 6291457 ')]+rows[1:]):
            text = '\n'.join(invalid)
            with self.assertRaises(ValueError):
                src.regions()

    def test_absolute_relative_and_cross_boundary_reads(self):
        with src.Section(100, 70, b'ABCDE') as f:
            self.assertEqual(f.seek(-30, 2), 70)
            self.assertEqual(f.read(2), b'AB')
            self.assertEqual(f.seek(1, 1), 73)
            with self.assertRaises(OSError):
                f.read(3)
            self.assertEqual(f.tell(), 73)
            self.assertEqual(f.read(2), b'DE')
            for off, n in ((69,2), (75,1), (70,-1)):
                f.seek(off)
                with self.assertRaises(OSError):
                    f.read(n)

    def test_wrong_footer_stops_before_decode(self):
        a, b = src.regions, src.block
        self.addCleanup(setattr, src, 'regions', a)
        self.addCleanup(setattr, src, 'block', b)
        part = next(iter(src.PARTS))
        src.regions = lambda: {(part,'tail'): b'bad', (part,'meta'): b'meta'}
        src.block = lambda folder, part, spec: spec
        with self.assertRaisesRegex(ValueError, 'footer'):
            next(src.groups(None))


if __name__ == '__main__':
    unittest.main()
