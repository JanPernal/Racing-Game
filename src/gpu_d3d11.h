#pragma once
#include "gpu.h"
#include <string>
#include <windows.h>
Gpu* startD3D11(HWND window, int w, int h, const std::string& shaders); // ends the program with a message in the log if it cannot start
