# SPDX-FileCopyrightText: 2026 Alex Argiropoulos
# SPDX-License-Identifier: GPL-2.0-or-later
cmake_minimum_required(VERSION 3.22)
project(moonlight-style CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_VISIBILITY_PRESET hidden)
set(CMAKE_AUTOMOC ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

find_package(Qt6 REQUIRED COMPONENTS Widgets)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
# KStyle and window shadows. Found by hand: KF6FrameworkIntegration's own CMake file asks
# for the development packages of half of KDE.
find_path(KSTYLE_INCLUDE kstyle.h PATH_SUFFIXES KF6/KStyle REQUIRED)            # libkf6style-dev
find_path(KFI_INCLUDE frameworkintegration_version.h PATH_SUFFIXES KF6/FrameworkIntegration REQUIRED)
find_path(KWS_INCLUDE kwindowshadow.h PATH_SUFFIXES KF6/KWindowSystem REQUIRED) # libkf6windowsystem-dev
find_library(KSTYLE_LIB NAMES KF6Style libKF6Style.so.6 REQUIRED)
find_library(KWS_LIB NAMES KF6WindowSystem libKF6WindowSystem.so.6 REQUIRED)

# The colours and the paper have one source, and it is not here.
set(GEN ${CMAKE_CURRENT_BINARY_DIR}/generated)
file(MAKE_DIRECTORY ${GEN})
add_custom_command(
  OUTPUT ${GEN}/palette.h ${GEN}/paper.png ${GEN}/paper-menu.png
  COMMAND Python3::Interpreter ${CMAKE_CURRENT_SOURCE_DIR}/generate.py ${GEN}
  DEPENDS generate.py ../decoration/generate.py ../palette.py ../paper.py)

add_library(moonlightstyle MODULE plugin.cpp style.cpp draw.cpp look.cpp ${GEN}/palette.h)
qt_add_resources(moonlightstyle paper PREFIX /moonlight-style BASE ${GEN} FILES ${GEN}/paper.png ${GEN}/paper-menu.png)
target_include_directories(moonlightstyle PRIVATE ${GEN} ${KSTYLE_INCLUDE} ${KFI_INCLUDE} ${KWS_INCLUDE})
target_compile_options(moonlightstyle PRIVATE -Wall -Wextra)
target_link_libraries(moonlightstyle PRIVATE Qt6::Widgets ${KSTYLE_LIB} ${KWS_LIB})
set_target_properties(moonlightstyle PROPERTIES
  PREFIX "" LIBRARY_OUTPUT_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}/plugins/styles)

# Paper for QML windows. Without Qt Quick's development package they stay flat.
find_package(Qt6 QUIET OPTIONAL_COMPONENTS Quick QuickWidgets) # qt6-declarative-dev
if(Qt6Quick_FOUND AND Qt6QuickWidgets_FOUND)
  add_library(quickpaper MODULE quickpaper.cpp ${GEN}/palette.h)
  add_dependencies(quickpaper moonlightstyle) # which generates the two files
  qt_add_resources(quickpaper quickpaper PREFIX /moonlight-quick BASE ${GEN} FILES ${GEN}/paper.png)
  target_include_directories(quickpaper PRIVATE ${GEN})
  target_compile_options(quickpaper PRIVATE -Wall -Wextra)
  target_link_libraries(quickpaper PRIVATE Qt6::Quick Qt6::QuickWidgets)
  set_target_properties(quickpaper PROPERTIES
    PREFIX "" LIBRARY_OUTPUT_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}/plugins/moonlight)
endif()

# A page of every control in every state, drawn without a screen: -DGALLERY=ON
option(GALLERY "Build the test page" OFF)
if(GALLERY)
  find_package(KF6ColorScheme REQUIRED)
  add_executable(gallery test/gallery.cpp)
  add_dependencies(gallery moonlightstyle)
  target_include_directories(gallery PRIVATE ${GEN})
  target_link_libraries(gallery PRIVATE Qt6::Widgets KF6::ColorScheme)
  add_executable(motion test/motion.cpp)
  add_dependencies(motion moonlightstyle)
  target_include_directories(motion PRIVATE ${GEN})
  target_link_libraries(motion PRIVATE Qt6::Widgets)
endif()

include(GNUInstallDirs)
install(TARGETS moonlightstyle DESTINATION ${CMAKE_INSTALL_LIBDIR}/qt6/plugins/styles)
if(TARGET quickpaper)
  install(TARGETS quickpaper DESTINATION ${CMAKE_INSTALL_LIBDIR}/qt6/plugins/moonlight)
endif()
