import os

from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, rmdir
from conan.tools.scm import Version

required_conan_version = ">=2.0.9"


class QtADS(ConanFile):
    name = "qt-advanced-docking-system-custom"
    version="4.5.0"
    description = (
        "Qt Advanced Docking System lets you create customizable layouts "
        "using a full featured window docking system similar to what is found "
        "in many popular integrated development environments (IDEs) such as "
        "Visual Studio."
    )
    license = "LGPL-2.1-or-later"
    topics = ("qt", "gui")

    package_type = "library"
    exports_sources = (
        "CMakeLists.txt", "src/**", "cmake/**",
        "LICENSE", "gnu-lgpl-v2.1.md",
    )
    settings = "os", "arch", "compiler", "build_type"
    options = {
        "shared": [True, False],
        "fPIC": [True, False],
    }
    default_options = {
        "shared": True,
        "fPIC": True,
    }
    implements = ["auto_shared_fpic"]

    @property
    def _qt_major(self):
        return Version(self.dependencies["qt"].ref.version).major

    @property
    def _min_cppstd(self):
        if self._qt_major >= 6:
            return 17
        else:
            return 14

    def layout(self):
        cmake_layout(self)

    def requirements(self):
        self.requires("qt/[>=5.15 <7]", transitive_headers=True)

    def build_requirements(self):
        self.tool_requires("qt/<host_version>")        
        self.tool_requires("cmake/[>=3.27 <4]") # to be able to use CMAKE_AUTOMOC_EXECUTABLE

    def validate(self):
        check_min_cppstd(self, self._min_cppstd)

    def generate(self):
        tc = CMakeToolchain(self)
        tc.cache_variables["ADS_VERSION"] = self.version
        tc.cache_variables["BUILD_EXAMPLES"] = "OFF"
        tc.cache_variables["BUILD_STATIC"] = not self.options.shared
        # https://github.com/githubuser0xFFFF/Qt-Advanced-Docking-System/blob/a16d17a8bf375127847ac8f40af1ebcdb841b13c/src/CMakeLists.txt#L12
        # TODO: the upstream Qt recipe should expose this variable
        qt_version = str(self.dependencies["qt"].ref.version)
        qt_include_root = self.dependencies["qt"].cpp_info.includedirs[0]
        tc.cache_variables[f"Qt{self._qt_major}Gui_PRIVATE_INCLUDE_DIRS"] = os.path.join(qt_include_root, "QtGui", qt_version, "QtGui")
        qt_tools_rootdir = self.conf.get("user.qt:tools_directory", None)
        if qt_tools_rootdir is None:
            qt_tools_rootdir = os.path.join(self.dependencies.build["qt"].package_folder, "bin")
        tc.cache_variables["CMAKE_AUTOMOC_EXECUTABLE"] = os.path.join(qt_tools_rootdir, "moc.exe" if self.settings_build.os == "Windows" else "moc")
        tc.cache_variables["CMAKE_AUTORCC_EXECUTABLE"] = os.path.join(qt_tools_rootdir, "rcc.exe" if self.settings_build.os == "Windows" else "rcc")
        tc.generate()
        deps = CMakeDeps(self)
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        cmake = CMake(self)
        cmake.install()
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        copy(self, "gnu-lgpl-v2.1.md", self.source_folder, os.path.join(self.package_folder, "licenses"))
        rmdir(self, os.path.join(self.package_folder, "LICENSE"))
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))

    def package_info(self):
        if Version(self.version) >= 4:
            # Actual library name as built by CMake: qtadvanceddocking-qt{N}
            actual_name = f"qtadvanceddocking-qt{self._qt_major}"
            # Alias name exposed to consumers (keeps the -custom suffix for identification)
            alias_name = f"qt{self._qt_major}advanceddocking-custom"
            self.cpp_info.includedirs.append(os.path.join("include", actual_name))
            actual_lib = f"{actual_name}d" if self.settings.build_type == "Debug" else actual_name
        else:
            actual_name = "qtadvanceddocking"
            alias_name = "qtadvanceddocking-custom"
            actual_lib = actual_name

        self.cpp_info.set_property("cmake_file_name", alias_name)
        self.cpp_info.set_property("cmake_target_name", f"ads::{alias_name}")
        self.cpp_info.requires = ["qt::qtCore", "qt::qtGui", "qt::qtWidgets"]

        if self.options.shared:
            self.cpp_info.libs = [actual_lib]
        else:
            self.cpp_info.defines.append("ADS_STATIC")
            self.cpp_info.libs = [f"{actual_lib}_static"]
