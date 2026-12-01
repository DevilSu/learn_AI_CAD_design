#!/bin/bash
# ==============================================================================
# Setup Python 3.14 virtual environment for learn_AI_CAD_design (Zero-sudo)
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
VENV_DIR="${REPO_ROOT}/.venv"

echo "=== Setting up learn_AI_CAD_design Python virtual environment ==="
if [ ! -d "${VENV_DIR}" ]; then
    echo "Creating virtual environment at ${VENV_DIR}..."
    python3 -m venv --system-site-packages "${VENV_DIR}"
else
    echo "Existing virtual environment found at ${VENV_DIR}."
fi

echo "Installing / upgrading dependencies from ${SCRIPT_DIR}/requirements.txt..."
"${VENV_DIR}/bin/pip" install --upgrade pip
"${VENV_DIR}/bin/pip" install -r "${SCRIPT_DIR}/requirements.txt"

echo "Verifying headless CAD & 3D-print verification stack..."
"${VENV_DIR}/bin/python" -c "
import importlib.metadata as md
import build123d
import trimesh
import manifold3d
import matplotlib
import PIL
import pytest

for pkg in ['build123d', 'cadquery-ocp-novtk', 'lib3mf', 'trimesh', 'manifold3d', 'matplotlib', 'Pillow', 'pytest']:
    print(f'{pkg:20s}: {md.version(pkg)}')
print('learn_AI_CAD_design environment verification SUCCESSFUL!')
"

echo "=== Setup complete! Activate with: source ${VENV_DIR}/bin/activate ==="
