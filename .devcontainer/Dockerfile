# CPU-only dev image: lint, tests, validate, studio_api checks and Remotion renders. No GPU tools on purpose:
# Ollama, ComfyUI and CUDA PyTorch stay on the host (see CONTRIBUTING.md, "Dev container").
FROM node:24-bookworm-slim

# Debian bookworm's python3 is 3.11, the version the repo pins. The lib* packages are what Remotion's
# headless Chrome needs (https://www.remotion.dev/docs/miscellaneous/linux-dependencies).
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates git sudo ffmpeg python3 python3-venv \
      libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libgbm1 libasound2 libxrandr2 libxkbcommon0 \
      libxfixes3 libxcomposite1 libxdamage1 libpango-1.0-0 libcairo2 libcups2 fonts-liberation \
    && rm -rf /var/lib/apt/lists/* \
    && echo "node ALL=(root) NOPASSWD:ALL" > /etc/sudoers.d/node && chmod 0440 /etc/sudoers.d/node

COPY --from=ghcr.io/astral-sh/uv:0.12.3 /uv /uvx /usr/local/bin/

ENV UV_PYTHON=3.11 UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy
USER node
