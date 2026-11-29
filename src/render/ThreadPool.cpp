// Fichier : ThreadPool.cpp
// Rôle : exécution concurrente d'une tâche sur plusieurs workers.
// Responsable : Personne C
// Dépendances : ThreadPool.hpp
// CHAÎNE DESCENDANTE : Renderer::render -> ThreadPool::run -> tâche de tuiles.
// CHAÎNE REMONTANTE : exception d'un worker -> ThreadPool::run
// -> Renderer::render.

#include "render/ThreadPool.hpp"

#include <algorithm>
#include <exception>
#include <mutex>

namespace rt {

// Remplace un nombre de workers nul par 1.
ThreadPool::ThreadPool(unsigned workerCount)
    : workerCount_(std::max(1u, workerCount)) {}

ThreadPool::~ThreadPool() = default;

void ThreadPool::run(const std::function<void()>& task) {
    std::exception_ptr firstError;
    std::mutex errorMutex;

    // Capture les exceptions pour les relancer après avoir joint tous les
    // threads.
    auto guarded = [&]() {
        try {
            task();
        } catch (...) {
            std::lock_guard<std::mutex> lock(errorMutex);
            if (!firstError) firstError = std::current_exception();
        }
    };

    // Le thread appelant participe aussi : seuls workerCount_ - 1 threads sont
    // créés.
    std::vector<std::thread> threads;
    threads.reserve(workerCount_ - 1);
    for (unsigned i = 0; i + 1 < workerCount_; ++i)
        threads.emplace_back(guarded);

    guarded();

    for (auto& t : threads) t.join();

    // Relance seulement après tous les join().
    if (firstError) std::rethrow_exception(firstError);
}

} // namespace rt