import os
import platform
import re
import textwrap

import pytest

from conan.test.assets.sources import gen_function_cpp
from test.conftest import tools_locations
from conan.test.utils.tools import TestClient


def _cmake_version(client):
    match = re.search(r"cmake version (\d+(?:\.\d+)*)", client.out)
    assert match, client.out
    return tuple(int(part) for part in match.group(1).split("."))


def _assert_cmake_version(client, requested):
    expected = tuple(int(part) for part in requested.split("."))
    actual = _cmake_version(client)
    cmake_location = tools_locations["cmake"].get(requested, {})
    configured_path = cmake_location.get("path", {}).get(platform.system())
    if configured_path and os.path.isdir(configured_path):
        # The configured version-specific installation must be the one being used
        assert actual[:len(expected)] == expected
    else:
        # Running with a system cmake fallback, which must at least satisfy the requirement
        assert actual >= expected


class TestToolsCustomVersions:

    @pytest.mark.tool("cmake")
    def test_default_cmake(self):
        client = TestClient()
        client.run_command('cmake --version')
        _assert_cmake_version(client, tools_locations["cmake"]["default"])

    @pytest.mark.tool("cmake", "3.19")
    def test_custom_cmake_3_19(self):
        client = TestClient()
        client.run_command('cmake --version')
        _assert_cmake_version(client, "3.19")

    @pytest.mark.tool("mingw64")
    @pytest.mark.tool("cmake", "3.19")
    @pytest.mark.skipif(platform.system() != "Windows",
                        reason="Mingw test")
    def test_custom_cmake_mingw64(self):
        client = TestClient()
        client.run_command('cmake --version')
        _assert_cmake_version(client, "3.19")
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
