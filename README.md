# Template_Py_Base
Template Repo to Create repos with Work Ready Python Env in docker Containers


Once you start, do not open in dev container the first time.
Need to change names first on:
-devcontainer.json:
{
**  "name": "EDSB Dev Container",**
  "dockerComposeFile": "../docker/docker-compose.yml",
**  "service": "edsb_base",**
  "workspaceFolder": "/workspace",

  "customizations": {
    "vscode": {
      "extensions": [
        "ms-python.python",
        "ms-python.vscode-pylance",
        "ms-toolsai.jupyter",
        "ms-python.black-formatter"
      ]
    }
  }
}

-docker-compose.yml
**name: dkr_edsb**

services:
**  edsb_base:**
    build:
      context: ..
      dockerfile: docker/Dockerfile

    volumes:
      - ..:/workspace

    working_dir: /workspace

    command: sleep infinity

