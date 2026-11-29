// Fichier : benchmark.cpp
// Rôle : squelette de mesure 1/2/4/8 threads et calcul du speedup.
// Responsable : Personne C
// Dépendances : Renderer.hpp, SceneParser.hpp, <chrono>, <iostream>
// ENTRÉES / SORTIES : il reçoit demo.scene et affiche médianes et speedups.
// Ce programme compare le temps de rendu avec plusieurs nombres de threads.


#include "render/Renderer.hpp"
#include "scene/SceneParser.hpp"

#include <algorithm>
#include <array>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <thread>

namespace {

bool sameImage(const rt::Image& lhs, const rt::Image& rhs) {
    if (lhs.width() != rhs.width() || lhs.height() != rhs.height()) {
        return false;
    }

    for (int y = 0; y < lhs.height(); ++y) {
        for (int x = 0; x < lhs.width(); ++x) {
            const rt::Color left = lhs.pixel(x, y);
            const rt::Color right = rhs.pixel(x, y);
            if (left.x() != right.x() || left.y() != right.y() ||
                left.z() != right.z()) {
                return false;
            }
        }
    }
    return true;
}

double median(std::array<double, 3> times) {
    std::sort(times.begin(), times.end());
    return times[1];
}

void printSettings(const rt::RenderSettings& s) {
    std::cout << "settings: " << s.width << "x" << s.height
              << ", samples=" << s.samplesPerPixel
              << ", depth=" << s.maxDepth
              << ", tile=" << s.tileSize << '\n';
}

} // namespace

int main() {
    try {
        //Scene
        const rt::Scene scene =
            rt::SceneParser::parseFile(std::string(RT_SOURCE_DIR) + "/scenes/demo.scene");
        std::cout << "####################### \n" 
                  << "Benchmarking scene\n" 
                  << std::string(RT_SOURCE_DIR) + "/scenes/demo.scene\n"
                  << "####################### \n";

        // Threads gathering
        const unsigned int hardwareThreads = std::thread::hardware_concurrency();
        std::cout << "hardware_concurrency: ";
        if (hardwareThreads == 0) {
            std::cout << "unknown\n";
        } else {
            std::cout << hardwareThreads << '\n';
        }
        constexpr std::array<unsigned, 6> threadCounts{1, 2, 4, 8, 12, 16};
        std::array<double, 6> medians{};

        // Reference image with 1 thread
        rt::RenderSettings baselineSettings;
        baselineSettings.threadCount = threadCounts[0];
        baselineSettings.samplesPerPixel = 16;
        printSettings(baselineSettings);
        const rt::Image reference =
            rt::Renderer(baselineSettings).render(scene);

        // Benchmarking with 1, 2, 4, 8, 12, 16 threads
        std::cout << "threads\tmedian_ms\tspeedup\n";
        for (std::size_t index = 0; index < threadCounts.size(); ++index) {
            if (threadCounts[index] > hardwareThreads && hardwareThreads != 0) {
                std::cout << threadCounts[index] << "\tSKIPPED\n";
                continue;
            }
            rt::RenderSettings settings;
            settings.threadCount = threadCounts[index];
            settings.samplesPerPixel = 16;
            const rt::Renderer renderer(settings);

            const rt::Image warmup = renderer.render(scene);
            if (!sameImage(reference, warmup)) {
                throw std::runtime_error("rendered image differs with " +
                                         std::to_string(threadCounts[index]) +
                                         " threads");
            }

            std::array<double, 3> times{};
            for (double& time : times) {
                const auto start = std::chrono::steady_clock::now();
                const rt::Image image = renderer.render(scene);
                const auto finish = std::chrono::steady_clock::now();
                time = std::chrono::duration<double, std::milli>(finish - start).count();

                if (!sameImage(reference, image)) {
                    throw std::runtime_error("rendered image differs with " +
                                             std::to_string(threadCounts[index]) +
                                             " threads");
                }
            }

            medians[index] = median(times);
            std::cout << threadCounts[index] << '\t' << std::fixed
                      << std::setprecision(3) << medians[index] << "   \t"
                      << std::setprecision(2) << medians[0] / medians[index] << '\n';
        }
    } catch (const std::exception& error) {
        std::cerr << "Benchmark failed: " << error.what() << '\n';
        return 1;
    }

    return 0;
}
