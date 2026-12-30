import platform
import unittest

import pytest

from conan.test.utils.tools import TestClient
from test.functional.utils import check_exe_run


@pytest.mark.tool("meson")
@pytest.mark.skipif(platform.system() not in ("Darwin", "Windows", "Linux"),
                    reason="Not tested for not mainstream boring operating systems")
class TestMesonBase(unittest.TestCase):
    def setUp(self):
        self.t = TestClient()

    def _check_binary(self):
        host_arch = self.t.get_default_host_profile().settings['arch']
        system = platform.system()
        compiler = {"Darwin": "apple-clang", "Windows": "msvc", "Linux": "gcc"}[system]
        # The compiler version depends on the CI image, so do not hardcode it here.
        # Check the compiler family and architecture, like other functional tests do.
        check_exe_run(self.t.out, "main", compiler, None, "Release", host_arch, None)
        if system == "Darwin":
            self.assertIn("main __clang_major__", self.t.out)
        elif system == "Windows":
            self.assertIn("main _MSC_VER19", self.t.out)
            self.assertIn("main _MSVC_LANG2014", self.t.out)
