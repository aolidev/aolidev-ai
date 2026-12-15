import os
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from testkit import run_hook, write


class EnsureTools(unittest.TestCase):
    def test_rtk_on_path_does_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "bin/rtk", "#!/bin/sh\n").chmod(0o755)
            env_file = Path(d, "env")
            code, out, err = run_hook("ensure_tools.py", {}, env={"PATH": f"{d}/bin:/usr/bin:/bin", "CLAUDE_ENV_FILE": str(env_file)})
            self.assertEqual((code, out, err), (0, None, ""))
            self.assertFalse(env_file.exists())

    def test_installed_rtk_off_path_is_added_to_env_file(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "data/bin/rtk", "#!/bin/sh\n").chmod(0o755)
            env_file = Path(d, "env")
            env = {"PATH": "/usr/bin:/bin", "HOME": d, "CLAUDE_PLUGIN_DATA": f"{d}/data", "CLAUDE_ENV_FILE": str(env_file)}
            code, _, err = run_hook("ensure_tools.py", {}, env=env)
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(env_file.read_text(), f'export PATH="{d}/data/bin:$PATH"\n')

    def test_install_that_leaves_no_binary_raises(self):
        import ensure_tools
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"PATH": "/nowhere", "HOME": d, "CLAUDE_PLUGIN_DATA": d}), \
                mock.patch.object(ensure_tools, "install") as install:
            with self.assertRaises(RuntimeError):
                ensure_tools.main({})
            install.assert_called_once()


if __name__ == "__main__":
    unittest.main()
