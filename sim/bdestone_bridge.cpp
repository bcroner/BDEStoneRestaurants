#include <arpa/inet.h>
#include <cmath>
#include <cstring>
#include <iostream>
#include <string>
#include <sys/socket.h>
#include <unistd.h>

struct ThermalFluidState {
    double core_temp_c = 4.0;
    double target_temp_c = 54.5;
    double shear_rate_s = 0.0;
    double viscosity_pa_s = 0.001;

    void update(const std::string& action, double dt_s = 0.25) {
        if (action.find("sous_vide") != std::string::npos) {
            target_temp_c = 54.5;
            shear_rate_s = 12.0;
        } else if (action.find("bake") != std::string::npos) {
            target_temp_c = 220.0;
            shear_rate_s = 0.0;
        } else if (action.find("sear") != std::string::npos || action.find("binchotan") != std::string::npos) {
            target_temp_c = 340.0;
            shear_rate_s = 0.0;
        } else if (action.find("blend") != std::string::npos || action.find("shake") != std::string::npos) {
            target_temp_c = -4.0;
            shear_rate_s = 1850.0;
            viscosity_pa_s = 0.42 / std::pow(std::max(1.0, shear_rate_s), 0.35);
        } else if (action.find("cold") != std::string::npos || action.find("chill") != std::string::npos) {
            target_temp_c = 2.5;
            shear_rate_s = 0.0;
        }
        const double k = 0.18;
        core_temp_c += (target_temp_c - core_temp_c) * (1.0 - std::exp(-k * dt_s));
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

int main(int argc, char** argv) {
    int port = (argc > 1) ? std::stoi(argv[1]) : 5570;
    bool self_test = (argc > 2 && std::string(argv[2]) == "--self-test");

    ThermalFluidState state;
    if (self_test) {
        state.update("sous_vide_hold", 5.0);
        state.update("blend_frozen", 2.0);
        std::cout << "[SELF-TEST OK] core_temp_c=" << state.core_temp_c
                  << " shear_rate_s=" << state.shear_rate_s
                  << " viscosity_pa_s=" << state.viscosity_pa_s << "\n";
        return 0;
    }

    int fd = socket(AF_INET, SOCK_DGRAM, 0);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_addr.s_addr = INADDR_ANY;
    addr.sin_port = htons(static_cast<uint16_t>(port));

    if (bind(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0) {
        std::cerr << "Failed to bind UDP port " << port << "\n";
        return 1;
    }

    std::cout << "[bdestone_bridge] Listening on UDP :" << port << " for GrabABot / bdd_kitchen_sim...\n";
    char buf[8192];
    while (true) {
        ssize_t n = recvfrom(fd, buf, sizeof(buf) - 1, 0, nullptr, nullptr);
        if (n <= 0) continue;
        buf[n] = '\0';
        std::string msg(buf);
        std::string action = extract_json_str(msg, "bot_action");
        std::string dish = extract_json_str(msg, "dish");
        std::string event = extract_json_str(msg, "event");

        if (!event.empty()) {
            std::cout << "[EVENT] " << event << " | " << dish << "\n";
            continue;
        }
        state.update(action);
        std::cout << "[TELEMETRY] Dish=\"" << dish << "\" Action=" << action
                  << " | T_core=" << state.core_temp_c << "C"
                  << " | Shear=" << state.shear_rate_s << "s^-1"
                  << " | Visc=" << state.viscosity_pa_s << "Pa*s\n";
    }
    close(fd);
    return 0;
}
