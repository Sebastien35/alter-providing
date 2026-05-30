#!/usr/bin/env bash
set -euo pipefail

CLUSTER_NAME="ollama-dev"

echo "==> Creating k3d cluster: $CLUSTER_NAME"
k3d cluster create "$CLUSTER_NAME" \
  --agents 2 \
  --port "80:80@loadbalancer" \
  --port "443:443@loadbalancer" \
  --k3s-arg "--disable=traefik@server:0"  # we'll install Traefik via helm for more control

echo "==> Waiting for cluster to be ready..."
kubectl wait --for=condition=Ready nodes --all --timeout=60s

echo "==> Applying base namespace and manifests..."
kubectl apply -f k8s/base/namespace.yaml
kubectl apply -f k8s/base/ollama/
kubectl apply -f k8s/base/gateway/
kubectl apply -f k8s/base/ingress.yaml

echo "==> Installing KEDA..."
kubectl apply --server-side -f https://github.com/kedacore/keda/releases/download/v2.16.0/keda-2.16.0.yaml

echo "==> Done. Cluster is up."
echo "    Pull a model:  kubectl exec -n ollama deploy/ollama -- ollama pull qwen2.5:0.5b"
echo "    Gateway:       http://ollama.localhost/v1/models"
echo "    Open WebUI:    http://webui.localhost"
