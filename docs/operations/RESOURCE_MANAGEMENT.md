# Local resource management

## Known hardware profile

Dell Precision 5530; 16 GB RAM; 512 GB physical storage with a 312 GB partition; NVIDIA Quadro P1000 with 4 GB VRAM; driver 555.99 (owner supplied). Host Python 3.15.2; Node 26.13.1/npm 11.20.0. Do not change host drivers or runtime software without explicit approval.

## GPU policy

Initial local LLM execution is CPU-only in a separate Ollama Docker service. Do not install NVIDIA Container Toolkit, CUDA Toolkit or update the driver for the first build. Architecture may include a future configurable compute profile (`cpu`, `gpu` when later verified, `auto` only when explicitly enabled). GPU must remain disabled until owner approves a driver/runtime compatibility test.

## Workload separation

API, database, Redis, background workers, model training and LLM are separate resource consumers. Limit worker concurrency and training memory; avoid simultaneous heavy training/LLM jobs on 16 GB RAM. Keep the prediction path usable when the LLM is stopped. Monte Carlo defaults are configurable and resource-aware.

## Storage

Track Docker images/volumes, raw data, Parquet archives, MLflow artifacts, model weights, logs and backups. Warn before capacity becomes critical. Do not silently prune important records. Use retention/archival policies with explicit owner approval.

## Monitoring

Record memory, CPU, disk, container restarts, queue depth, job duration and optional GPU status. Report when a model/job is deferred because resources are constrained.
