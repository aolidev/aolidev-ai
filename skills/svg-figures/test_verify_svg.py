"""verify_svg.py: SMIL animation fails (SF-44); CSS animation only under no-preference passes (SF-43)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VERIFY = Path(__file__).with_name("verify_svg.py")
HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900"><title>t</title>'


def run(body):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False) as f:
        f.write(HEAD + body + "</svg>")
    return subprocess.run([sys.executable, "-I", str(VERIFY), f.name], capture_output=True, text=True)


class Verify(unittest.TestCase):
    def test_smil_fails(self):
        r = run('<circle r="5" fill="var(--primary, #d9d047)"><animate attributeName="r" to="9"/></circle>')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("SF-44", r.stdout + r.stderr)

    def test_css_animation_under_no_preference_passes(self):
        css = ("<style>@media (prefers-reduced-motion: no-preference)"
               "{.p{animation:p 2s infinite}@keyframes p{to{opacity:.5}}}</style>")
        r = run(css + '<circle class="p" r="5" fill="var(--primary, #d9d047)"/>')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
