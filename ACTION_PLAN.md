# Action Plan — Ollama on Kubernetes

Plateforme d'hébergement, monitoring et autoscaling de modèles Ollama sur Kubernetes.
Projet personnel — montée en compétence — environnement de dev local, CPU only.

---

## Stack technique

| Couche | Outil |
|---|---|
| Distribution K8s | **k3d** (k3s dans Docker) — Traefik inclus, multi-nœuds simulables |
| Inférence | **Ollama** (image CPU) + `qwen2.5:0.5b` |
| API Gateway | **FastAPI** — auth API key, routage, rate-limit, exposition `queue_depth` |
| Autoscaling | **KEDA** + trigger Prometheus sur `queue_depth` |
| Métriques | **Prometheus** |
| Dashboards | **Grafana** |
| Logs | **Loki + Promtail** |
| Ingress | **Traefik** (livré avec k3d) |
| Stockage modèles | **PVC** (ReadOnlyMany en dev) — pré-rempli, pas de re-pull par pod |
| UI / clients | **Open WebUI**, Continue, OpenCode |

---

## Architecture cible

```
Users (Open WebUI / Continue / OpenCode)
  │ HTTP local
  ▼
[Ingress — Traefik]
  ▼
[FastAPI Gateway]  ← auth, rate-limit, compteur queue → expose queue_depth à Prometheus
  ▼ Service ClusterIP (load-balance)
[Deployment "ollama" — N réplicas]
  Pod(CPU) | Pod(CPU) | Pod(CPU)   ← limites cpu/memory, modèle 0.5B
  ▲
[KEDA ScaledObject] ← Prometheus: queue_depth / réplicas > seuil → scale up
  │
[PVC modèles] (ReadOnlyMany — partagé, pré-rempli)

Observabilité : Prometheus → Grafana | Loki + Promtail
```

---

## Logique d'autoscaling

- FastAPI tient un compteur des requêtes en attente → exposé comme métrique Prometheus `queue_depth`
- KEDA lit `queue_depth` via un ScaledObject avec trigger Prometheus
- Règle : `sum(queue_depth) / count(pods ollama) > 3` → scale up
- Bornes : `minReplicaCount: 1` (ou 0 pour scale-to-zero), `maxReplicaCount: 4`
- `cooldownPeriod: 120s` pour éviter le flapping

> **Ne pas scaler sur le CPU brut** — métrique trompeuse pour du LLM. Toujours utiliser `queue_depth` (+ latence en complément).

---

## Phases

### Phase 0 — Socle local *(sans K8s)*
- [ ] Lancer Ollama + modèle 0.5B (`qwen2.5:0.5b`) en Docker
- [ ] Brancher Open WebUI dessus
- [ ] Valider l'inférence CPU de bout en bout

### Phase 1 — Cluster K8s
- [ ] Créer un cluster k3d (`--agents 2` pour simuler plusieurs nœuds)
- [ ] Déployer Ollama en Deployment + Service ClusterIP
- [ ] Configurer un Ingress Traefik
- [ ] Rebrancher Open WebUI via l'Ingress

### Phase 2 — API Gateway FastAPI
- [ ] Écrire l'app FastAPI : auth par clé API, routage vers Ollama, rate limiting
- [ ] Implémenter le compteur `queue_depth` (in-memory ou Redis)
- [ ] Exposer un endpoint `/metrics` au format Prometheus
- [ ] Déployer le Gateway en Deployment devant Ollama

### Phase 3 — Observabilité
- [ ] Déployer Prometheus (scrape `/metrics` du gateway + cAdvisor pour RAM/CPU des pods)
- [ ] Déployer Grafana avec dashboards : réplicas actifs, file d'attente, RAM/CPU par pod, latence
- [ ] Déployer Loki + Promtail pour les logs centralisés
- [ ] Ajouter un panneau d'événements de scaling dans Grafana

### Phase 4 — Autoscaling *(objectif central)*
- [ ] Installer KEDA sur le cluster
- [ ] Écrire le ScaledObject ciblant le Deployment `ollama`, trigger `queue_depth` Prometheus
- [ ] Écrire un script de test de charge pour déclencher le scale-up
- [ ] Observer les événements de scaling dans Grafana en temps réel

### Phase 5 — Affinage
- [ ] Mettre en place le PVC partagé (ReadOnlyMany) pré-rempli avec les modèles
- [ ] Ajouter une readiness probe sur les pods Ollama (prêt seulement quand le modèle est chargé en RAM)
- [ ] Tuner le cooldown pour éviter de tuer un pod fraîchement démarré
- [ ] Tester le scale-to-zero (`minReplicaCount: 0`)
- [ ] Ajouter la latence comme métrique de scaling secondaire

---

## Risques et mitigations

| Risque | Mitigation |
|---|---|
| RAM machine épuisée par N pods | Borner `maxReplicaCount`, fixer des limites `memory` par pod |
| Latence au scale-up (pod froid) | PVC partagé pré-rempli + readiness probe + cooldown long |
| Flapping (scale up/down en boucle) | Cooldown + hystérésis sur les seuils |
| Mauvaise métrique (scale sur CPU) | S'en tenir à `queue_depth` / latence uniquement |
| Sur-ingénierie | Livrer du fonctionnel à chaque phase avant de passer à la suivante |

---

## Compétences visées

| Brique | Compétence acquise |
|---|---|
| Deployment + Service | Bases orchestration, networking interne |
| Ingress Traefik | Exposition, routing |
| PVC | Stockage persistant, modes d'accès |
| Readiness/liveness probes | Cycle de vie des pods |
| Prometheus + Grafana | Observabilité, métriques custom |
| KEDA + ScaledObject | **Autoscaling event-driven** (compétence phare) |
| FastAPI gateway | Pattern API Gateway, auth, exposition de métriques |
