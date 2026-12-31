CXX ?= clang++
CXXFLAGS ?= -std=c++20 -O3 -Wall -Wextra
IMGUI_DIR = third_party/imgui

IMGUI_SRCS = \
	$(IMGUI_DIR)/imgui.cpp \
	$(IMGUI_DIR)/imgui_draw.cpp \
	$(IMGUI_DIR)/imgui_tables.cpp \
	$(IMGUI_DIR)/imgui_widgets.cpp \
	$(IMGUI_DIR)/backends/imgui_impl_glfw.cpp \
	$(IMGUI_DIR)/backends/imgui_impl_opengl2.cpp

UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Darwin)
	BREW_PREFIX := $(shell brew --prefix 2>/dev/null || echo /opt/homebrew)
	GUI_FLAGS = -I$(IMGUI_DIR) -I$(IMGUI_DIR)/backends -I$(BREW_PREFIX)/include -L$(BREW_PREFIX)/lib -lglfw -framework OpenGL
else
	GUI_FLAGS = -I$(IMGUI_DIR) -I$(IMGUI_DIR)/backends -lglfw -lGL -pthread
endif

all: gui

gui:
	$(CXX) $(CXXFLAGS) bdestone_bridge.cpp $(IMGUI_SRCS) $(GUI_FLAGS) -o bdestone_bridge

headless:
	$(CXX) $(CXXFLAGS) -DBDE_HEADLESS_ONLY bdestone_bridge.cpp -pthread -o bdestone_bridge_headless

clean:
	rm -f bdestone_bridge bdestone_bridge_headless
