"""Runs basal-serve on a Modal GPU. Untested draft: see specs/agentic-e2e.md ("Running basal").

Usage: pip install modal==1.7.0 && modal setup && modal serve scripts/agentic/basal_modal.py
"""

import subprocess

import modal

MODEL = "Remek/basal-2.0-4.5B"
PORT = 8000
MINUTES = 60

image = (
    modal.Image.from_registry("nvidia/cuda:12.8.1-devel-ubuntu22.04", add_python="3.12")
    .pip_install("torch==2.11.0", index_url="https://download.pytorch.org/whl/cu128")
    .pip_install("basal[fp8] @ https://github.com/rkinas/basal/archive/refs/tags/v2.8.1.tar.gz")
)
hf_cache = modal.Volume.from_name("huggingface-cache", create_if_missing=True)
app = modal.App("basal-e2e")


@app.server(
    image=image,
    gpu="L4",
    port=PORT,
    scaledown_window=5 * MINUTES,
    startup_timeout=10 * MINUTES,
    volumes={"/root/.cache/huggingface": hf_cache},
)
class Basal:
    @modal.enter()
    def start(self):
        # --template-prefix off is required for this model (see the model card).
        self.proc = subprocess.Popen(
            ["basal-serve", "--model", MODEL, "--mode", "fast",
             "--template-prefix", "off", "--host", "0.0.0.0", "--port", str(PORT)]
        )

    @modal.exit()
    def stop(self):
        self.proc.terminate()
