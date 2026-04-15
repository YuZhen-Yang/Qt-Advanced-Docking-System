from conan import ConanFile
from conan.tools.build import can_run
from conan.tools.cmake import cmake_layout, CMake, CMakeToolchain, CMakeDeps
from conan.tools.scm import Version
import os


class TestPackageConan(ConanFile):
    settings = "os", "arch", "compiler", "build_type"

    def requirements(self):
        self.requires(self.tested_reference_str)
        # Declare qt as a direct dependency so CMakeToolchain includes Qt's
        # cmake paths in CMAKE_PREFIX_PATH, enabling find_package(Qt5 COMPONENTS ...)
        # to resolve Qt's real IMPORTED targets (with IMPORTED_LOCATION).
        self.requires("qt/[*]")

    def build_requirements(self):
        self.tool_requires("qt/<host_version>")

    def layout(self):
        cmake_layout(self)

    @property
    def _qt_major(self):
        return Version(self.dependencies["qt"].ref.version).major

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["QT_VERSION_MAJOR"] = str(self._qt_major)
        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def test(self):
        if can_run(self):
            bin_path = os.path.join(self.cpp.build.bindir, "example")
            self.run(bin_path, env="conanrun")
