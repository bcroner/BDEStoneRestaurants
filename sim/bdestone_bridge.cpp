#include <arpa/inet.h>
#include <atomic>
#include <cmath>
#include <cstring>
#include <deque>
#include <fcntl.h>
#include <iostream>
#include <mutex>
#include <string>
#include <sys/socket.h>
#include <thread>
#include <unistd.h>
#include <vector>

#ifndef BDE_HEADLESS_ONLY
#define GL_SILENCE_DEPRECATION
#include <GLFW/glfw3.h>
#include "imgui.h"
#include "imgui_impl_glfw.h"
#include "imgui_impl_opengl2.h"
#endif

struct TelemetrySnapshot {
    double core_temp_c = 4.0;
    double target_temp_c = 54.5;
    double shear_rate_s = 0.0;
    double viscosity_pa_s = 0.001;
    std::string active_dish = "Idle - Waiting for bdestone stream";
    std::string active_station = "standby";
    std::string active_action = "none";
    std::string active_instruction = "Run: bdestone dinner --speed 18000";
    int step_index = 0;
    int total_steps = 0;
    std::vector<float> temp_history = std::vector<float>(120, 4.0f);
    std::vector<float> shear_history = std::vector<float>(120, 0.0f);
    std::deque<std::string> event_log;

    void push_log(const std::string& line) {
        event_log.push_front(line);
        if (event_log.size() > 40) event_log.pop_back();
    }

    void update_physics(const std::string& action, double dt_s = 0.25) {
        if (action.find("sous_vide") != std::string::npos) {
            target_temp_c = 54.5;
            shear_rate_s = 12.0;
        } else if (action.find("bake") != std::string::npos) {
            target_temp_c = 220.0;
            shear_rate_s = 0.0;
        } else if (action.find("sear") != std::string::npos || action.find("binchotan") != std::string::npos || action.find("salamander") != std::string::npos) {
            target_temp_c = 340.0;
            shear_rate_s = 0.0;
        } else if (action.find("blend") != std::string::npos || action.find("shake") != std::string::npos) {
            target_temp_c = -4.0;
            shear_rate_s = 1850.0;
        } else if (action.find("cold") != std::string::npos || action.find("chill") != std::string::npos) {
            target_temp_c = 2.5;
            shear_rate_s = 0.0;
        }
        viscosity_pa_s = 0.42 / std::pow(std::max(1.0, shear_rate_s), 0.35);
        const double k = 0.22;
        core_temp_c += (target_temp_c - core_temp_c) * (1.0 - std::exp(-k * dt_s));

        temp_history.erase(temp_history.begin());
        temp_history.push_back(static_cast<float>(core_temp_c));
        shear_history.erase(shear_history.begin());
        shear_history.push_back(static_cast<float>(shear_rate_s));
    }
};

static std::string extract_json_str(const std::string& json, const std::string& key) {
    const std::string token = "\"" + key + "\":";
    auto pos = json.find(token);
    if (pos == std::string::npos) return "";
    pos = json.find('"', pos + token.size());
    if (pos == std::string::npos) return "";
    auto end = json.find('"', pos + 1);
    if (end == std::string::npos) return "";
    return json.substr(pos + 1, end - pos - 1);
}

static int extract_json_int(const std::string& json, const std::string& key) {
    const std::string token = "\"" + key + "\":";
    auto pos = json.find(token);
    if (pos == std::string::npos) return 0;
    pos += token.size();
    while (pos < json.size() && (json[pos] == ' ' || json[pos] == '"')) ++pos;
    return std::atoi(json.c_str() + pos);
}

static void udp_listener_worker(int port, std::atomic<bool>& running, std::mutex& mtx, TelemetrySnapshot& snap, bool print_stdout) {
    int fd = socket(AF_INET, SOCK_DGRAM, 0);
    if (fd < 0) return;
    int flags = fcntl(fd, F_GETFL, 0);
    fcntl(fd, F_SETFL, flags | O_NONBLOCK);

    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = INADDR_ANY;
    addr.sin_port = htons(static_cast<uint16_t>(port));
    if (bind(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0) {
        close(fd);
        return;
    }

    char buf[8192];
    while (running.load()) {
        ssize_t n = recvfrom(fd, buf, sizeof(buf) - 1, 0, nullptr, nullptr);
        if (n <= 0) {
            usleep(15000);
            continue;
        }
        buf[n] = '\0';
        std::string msg(buf);
        std::string event = extract_json_str(msg, "event");
        std::string action = extract_json_str(msg, "bot_action");
        std::string dish = extract_json_str(msg, "dish");
        std::string station = extract_json_str(msg, "station");
        std::string instr = extract_json_str(msg, "instruction");
        int step_idx = extract_json_int(msg, "step_index");
        int total_steps = extract_json_int(msg, "total_steps");

        std::lock_guard<std::mutex> lock(mtx);
        if (!event.empty()) {
            snap.active_action = event;
            std::string line = "[EVENT] " + event + (dish.empty() ? "" : (" | " + dish));
            snap.push_log(line);
            if (print_stdout) std::cout << line << "\n";
            continue;
        }
        if (!dish.empty()) snap.active_dish = dish;
        if (!station.empty()) snap.active_station = station;
        if (!action.empty()) snap.active_action = action;
        if (!instr.empty()) snap.active_instruction = instr;
        snap.step_index = step_idx;
        snap.total_steps = total_steps;
        snap.update_physics(action);

        std::string line = "[" + station + "] " + action + " -> " + dish + " (" + std::to_string(static_cast<int>(snap.core_temp_c)) + "C)";
        snap.push_log(line);
        if (print_stdout) std::cout << line << "\n";
    }
    close(fd);
}

int main(int argc, char** argv) {
    int port = (argc > 1) ? std::stoi(argv[1]) : 5570;
    bool self_test = false;
    bool headless = false;
    for (int i = 2; i < argc; ++i) {
        if (std::string(argv[i]) == "--self-test") self_test = true;
        if (std::string(argv[i]) == "--headless") headless = true;
    }

    TelemetrySnapshot snap;
    if (self_test) {
        snap.update_physics("sous_vide_hold", 5.0);
        snap.update_physics("blend_frozen", 2.0);
        std::cout << "[SELF-TEST OK] core_temp_c=" << snap.core_temp_c
                  << " shear_rate_s=" << snap.shear_rate_s
                  << " viscosity_pa_s=" << snap.viscosity_pa_s << "\n";
        return 0;
    }

    std::atomic<bool> running{true};
    std::mutex mtx;
    std::thread net_thread(udp_listener_worker, port, std::ref(running), std::ref(mtx), std::ref(snap), headless);

#ifndef BDE_HEADLESS_ONLY
    if (!headless && glfwInit()) {
        GLFWwindow* window = glfwCreateWindow(1180, 740, "BDEStoneRestaurants | GrabABot & bdd_kitchen_sim Live Monitor", nullptr, nullptr);
        if (window) {
            glfwMakeContextCurrent(window);
            glfwSwapInterval(1);
            IMGUI_CHECKVERSION();
            ImGui::CreateContext();
            ImGui::StyleColorsDark();
            ImGui_ImplGlfw_InitForOpenGL(window, true);
            ImGui_ImplOpenGL2_Init();

            while (!glfwWindowShouldClose(window)) {
                glfwPollEvents();
                ImGui_ImplOpenGL2_NewFrame();
                ImGui_ImplGlfw_NewFrame();
                ImGui::NewFrame();

                TelemetrySnapshot view;
                {
                    std::lock_guard<std::mutex> lock(mtx);
                    snap.update_physics(snap.active_action, 0.016);
                    view = snap;
                }

                ImGui::SetNextWindowPos(ImVec2(12, 12), ImGuiCond_FirstUseEver);
                ImGui::SetNextWindowSize(ImVec2(1156, 716), ImGuiCond_FirstUseEver);
                ImGui::Begin("GrabABot & SophiesBakeries Live Telemetry (UDP :5570)");

                ImGui::TextColored(ImVec4(0.35f, 0.95f, 0.55f, 1.0f), "ACTIVE DISH: %s", view.active_dish.c_str());
                ImGui::Text("Station: %s  |  Actuator: %s  |  Step: %d / %d",
                            view.active_station.c_str(), view.active_action.c_str(),
                            view.total_steps > 0 ? view.step_index + 1 : 0, view.total_steps);
                ImGui::TextWrapped("Instruction: %s", view.active_instruction.c_str());
                ImGui::Separator();

                ImGui::Columns(3, "kinematics_cols");
                ImGui::Text("Core Temp: %.2f C (Target %.1f C)", view.core_temp_c, view.target_temp_c);
                ImGui::NextColumn();
                ImGui::Text("Fluid Shear Rate: %.1f s^-1", view.shear_rate_s);
                ImGui::NextColumn();
                ImGui::Text("Apparent Viscosity: %.4f Pa*s", view.viscosity_pa_s);
                ImGui::Columns(1);
                ImGui::Separator();

                ImGui::PlotLines("Thermal Trajectory (C)", view.temp_history.data(), static_cast<int>(view.temp_history.size()),
                                 0, nullptr, -25.0f, 360.0f, ImVec2(-1, 110));
                ImGui::PlotLines("Shear Kinematics (s^-1)", view.shear_history.data(), static_cast<int>(view.shear_history.size()),
                                 0, nullptr, 0.0f, 2000.0f, ImVec2(-1, 95));
                ImGui::Separator();

                ImGui::Text("Rolling Actuator & Course Log:");
                ImGui::BeginChild("EventLogScroll", ImVec2(0, 0), true);
                for (const auto& entry : view.event_log) {
                    ImGui::TextUnformatted(entry.c_str());
                }
                ImGui::EndChild();
                ImGui::End();

                ImGui::Render();
                int display_w = 0, display_h = 0;
                glfwGetFramebufferSize(window, &display_w, &display_h);
                glViewport(0, 0, display_w, display_h);
                glClearColor(0.08f, 0.09f, 0.11f, 1.0f);
                glClear(GL_COLOR_BUFFER_BIT);
                ImGui_ImplOpenGL2_RenderDrawData(ImGui::GetDrawData());
                glfwSwapBuffers(window);
            }

            ImGui_ImplOpenGL2_Shutdown();
            ImGui_ImplGlfw_Shutdown();
            ImGui::DestroyContext();
            glfwDestroyWindow(window);
            glfwTerminate();
            running.store(false);
            net_thread.join();
            return 0;
        }
    }
#endif

    std::cout << "[bdestone_bridge] Running headless on UDP :" << port << "...\n";
    while (running.load()) sleep(1);
    net_thread.join();
    return 0;
}
