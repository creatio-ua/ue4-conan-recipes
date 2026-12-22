# from conans import ConanFile, CMake, tools
from conans import ConanFile, CMake, tools
import os
import re

class libSqlite3Ue4Conan(ConanFile):
    name = "libsqlite3-ue4"
    version = "3.54.1"
    license = "LGPL-2.1-or-later"
    url = "https://github.com/adamrehn/ue4-conan-recipes/libsqlite3-ue4"
    description = "libSqlite3 custom build for Unreal Engine"
    settings = "os", "compiler", "build_type", "arch"
    generators = "cmake", "cmake_find_package"
    build_requires = (
        "cmake/3.30.1"
    )


    def source(self):
        self.run(f"git clone --branch v{self.version} --single-branch --progress --depth=1 https://github.com/creatio-ua/libsqlite3.git")

 
    def replace_with_re(self, filePath, pattern, replacement):
        # Ensure the file exists
        if not os.path.exists(filePath):
            raise FileNotFoundError(f"{filePath} not found!")

        # Read and modify the file content using regex
        with open(filePath, "r", encoding="utf-8") as file:
            content = file.read()

        # Replace the pattern in the content
        new_content = re.sub(pattern, replacement, content)

        # Write the modified content back to the file
        with open(filePath, "w", encoding="utf-8") as file:
            file.write(new_content)


    def cmake_flags(self):
        return [
            "-DBUILD_SHARED_LIBS=ON",
        ]

    def generate(self):
        tools.replace_in_file("libsqlite3/CMakeLists.txt",
            "STATIC",
            "SHARED")
        tools.replace_in_file("libsqlite3/CMakeLists.txt",
            "add_compile_options(-Wall)",
            "add_compile_options(-w)")
        self.replace_with_re("libsqlite3/CMakeLists.txt", 
            re.compile(r"# Linking\s*target_link_libraries\(sqlite3\)", re.IGNORECASE),
"""
add_executable(sqlite sqlite3.c shell.c sqlite3.h sqlite3ext.h)
add_definitions(-DSQLITE_ENABLE_RTREE=ON)
add_definitions(-DSQLITE_ENABLE_FTS4=ON)
add_definitions(-DSQLITE_ENABLE_FTS5=ON)
add_definitions(-DSQLITE_ENABLE_JSON1=ON)
add_definitions(-DSQLITE_ENABLE_RBU=ON)
add_definitions(-DSQLITE_ENABLE_STAT4=ON)
add_definitions(-DSQLITE_ENABLE_COLUMN_METADATA=ON)
add_definitions(-DSQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION=ON)
add_definitions(-DSQLITE_THREADSAFE=1)

if(WIN32)
  add_custom_command(TARGET sqlite POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy $<TARGET_FILE:sqlite> ${CMAKE_BINARY_DIR}/sqlite3.exe
    DEPENDS sqlite)
  install(FILES ${CMAKE_BINARY_DIR}/sqlite3.exe DESTINATION bin)
else()
  include(FindThreads)
  target_link_libraries(sqlite m ${CMAKE_THREAD_LIBS_INIT} ${CMAKE_DL_LIBS})
  install(TARGETS sqlite RUNTIME DESTINATION bin)
endif()
       
target_compile_definitions(sqlite3 PRIVATE "SQLITE_API=__declspec(dllexport)")
       
file(GLOB HEADERS "*.h")
install(FILES ${HEADERS} DESTINATION include)

install(TARGETS sqlite3 ARCHIVE DESTINATION lib LIBRARY DESTINATION lib RUNTIME DESTINATION bin)

#include(GenerateExportHeader)
#generate_export_header(sqlite
#  EXPORT_MACRO_NAME SQLITE_API
#  EXPORT_FILE_NAME  sqlite3_export.h)

#if(MSVC AND BUILD_SHARED_LIBS)
#    install(FILES $<TARGET_PDB_FILE:sqlite3> DESTINATION lib)
#endif()

# Linking
target_link_libraries(sqlite3)
""")


    def build(self):
        cmake = CMake(self)
        cmake.configure(source_folder="libsqlite3", args=self.cmake_flags())
        cmake.build()


    def package(self):
        cmake = CMake(self)
        cmake.install()
        
    def package_info(self): #libcmt
        self.cpp_info.libs = tools.collect_libs(self)
        self.cpp_info.defines.append("SQLITE_API=__declspec(dllimport)")
        
        if self.settings.os == "Windows":
            sdk_dir = os.environ.get("WindowsSdkDir")
            if sdk_dir:
                legacy_stdio_definitions_path = os.path.join(sdk_dir, "Lib", "um", "x64", "legacy_stdio_definitions.lib")
                self.cpp_info.exelinkflags.append(legacy_stdio_definitions_path)
            else:
                self.cpp_info.system_libs.append("legacy_stdio_definitions.lib")  # Fallback