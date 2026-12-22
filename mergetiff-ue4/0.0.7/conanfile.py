from conans import ConanFile, CMake, tools

class MergetiffUe4Conan(ConanFile):
    name = "mergetiff-ue4"
    version = "0.0.7"
    license = "MIT"
    url = "https://github.com/adamrehn/ue4-conan-recipes/mergetiff-ue4"
    description = "mergetiff header-only package for Unreal Engine 4"
    generators = "cmake", "cmake_find_package"
    build_requires = (
        "cmake/3.30.1"
    )
    
    def source(self):
        self.run("git clone --progress --depth=1 https://github.com/creatio-ua/mergetiff-cxx.git -b v{}".format(self.version))
    
    def build(self):
        
        # Install the mergetiff headers
        cmake = CMake(self)
        cmake.configure(source_folder="mergetiff-cxx", args=["-DHEADER_ONLY=ON"])
        cmake.install()
