# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
cmake_minimum_required(VERSION 3.22)
project(moonlight-decoration CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_VISIBILITY_PRESET hidden)
set(CMAKE_AUTOMOC ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

find_package(Qt6 REQUIRED COMPONENTS Gui)
find_package(KF6CoreAddons REQUIRED)
find_package(KDecoration3 REQUIRED)     # libkdecorations3-dev
find_package(Python3 REQUIRED COMPONENTS Interpreter)

# The colours and the paper have one source, and it is not here.
set(GEN ${CMAKE_CURRENT_BINARY_DIR}/generated)
file(MAKE_DIRECTORY ${GEN})
add_custom_command(
  OUTPUT ${GEN}/palette.h ${GEN}/paper.png
  COMMAND Python3::Interpreter ${CMAKE_CURRENT_SOURCE_DIR}/generate.py ${GEN}
  DEPENDS generate.py ../palette.py ../paper.py)

add_library(moonlight MODULE decoration.cpp button.cpp ${GEN}/palette.h)
qt_add_resources(moonlight paper PREFIX /moonlight BASE ${GEN} FILES ${GEN}/paper.png)
target_include_directories(moonlight PRIVATE ${GEN})
target_compile_options(moonlight PRIVATE -Wall -Wextra)
target_link_libraries(moonlight PRIVATE Qt6::Gui KF6::CoreAddons KDecoration3::KDecoration)
set_target_properties(moonlight PROPERTIES
  PREFIX "" LIBRARY_OUTPUT_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}/plugins/org.kde.kdecoration3)

include(GNUInstallDirs)
install(TARGETS moonlight DESTINATION ${CMAKE_INSTALL_LIBDIR}/qt6/plugins/org.kde.kdecoration3)
