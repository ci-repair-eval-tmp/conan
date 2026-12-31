import platform
import re
import textwrap

import pytest

from conan.test.assets.sources import gen_function_cpp
from test.conftest import tools_locations
from conan.test.utils.tools import TestClient


def _assert_cmake_version_at_least(client, minimum):
    """Check that the resolved cmake satisfies the requested minimum version.

    CI installs several exact cmake versions, but other environments only provide
    the cmake available in the PATH, which might be newer than the requested one.
    """
    client.run_command('cmake --version')
    match = re.search(r"cmake version (\d+\.\d+(?:\.\d+)?)", client.out)
    assert match is not None, "Could not find the cmake version in: {}".format(client.out)
    installed = [int(part) for part in match.group(1).split(".")]
    required = [int(part) for part in str(minimum).split(".")]
    size = max(len(installed), len(required))
    installed += [0] * (size - len(installed))
    required += [0] * (size - len(required))
    assert installed >= required, \
        "cmake version {} is lower than the required {}".format(match.group(1), minimum)


class TestToolsCustomVersions:

    @pytest.mark.tool("cmake")
    def test_default_cmake(self):
        client = TestClient()
        _assert_cmake_version_at_least(client, tools_locations["cmake"]["default"])

    @pytest.mark.tool("cmake", "3.19")
    def test_custom_cmake_3_19(self):
        client = TestClient()
        _assert_cmake_version_at_least(client, "3.19")

    @pytest.mark.tool("mingw64")
    @pytest.mark.tool("cmake", "3.19")
    @pytest.mark.skipif(platform.system() != "Windows",
                        reason="Mingw test")
    def test_custom_cmake_mingw64(self):
        client = TestClient()
        client.run_command('cmake --version')
        assert "cmake version 3.19" in client.out
        main = gen_function_cpp(name="main")
        cmakelist = textwrap.dedent("""
            set(CMAKE_CXX_COMPILER_WORKS 1)
            set(CMAKE_CXX_ABI_COMPILED 1)
            cmake_minimum_required(VERSION 3.15)
            project(App CXX)
            add_executable(app app.cpp)
            """)
        client.save({"CMakeLists.txt": cmakelist, "app.cpp": main})
        client.run_command('cmake . -G "MinGW Makefiles"')
        client.run_command("cmake --build .")
