#pragma once

// Fichier : ThreadPool.hpp
// Rôle : exécution d'une tâche sur plusieurs workers.
// Responsable : Personne C
// Dépendances : <functional>, <thread>, <vector>

#include <functional>
#include <thread>
#include <vector>

namespace rt {

class ThreadPool {
public:
    // EN CLAIR : ThreadPool distribue une même tâche entre plusieurs workers.
    // ENTRÉES / SORTIES : il reçoit un nombre de workers et une tâche, puis
    // attend la fin de leur exécution.
    // APPELÉ PAR : Renderer::render.
    // PAS À FAIRE ICI : ne pas découper le travail ni partager le RNG.
    explicit ThreadPool(unsigned workerCount);
    ~ThreadPool();
    ThreadPool(const ThreadPool&) = delete;
    ThreadPool& operator=(const ThreadPool&) = delete;
    // Exécute task sur workerCount workers, thread appelant inclus, puis relance
    // la première exception après avoir joint tous les threads.
    void run(const std::function<void()>& task);

private:
    unsigned workerCount_;
};

} // namespace rt