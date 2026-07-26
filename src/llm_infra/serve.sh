#!/bin/bash
# Make it executable

export MODEL_NAME=${MODEL_NAME:-'Qwen/Qwen2.5-72B-Instruct-AWQ'}
export MAX_MODEL_LEN=${MAX_MODEL_LEN:-8192}
export TENSOR_PARALLEL_SIZE=${TENSOR_PARALLEL_SIZE:-1}
export GPU_MEMORY_UTILIZATION=${GPU_MEMORY_UTILIZATION:-0.90}

python -m vllm.entrypoints.openai.api_server \
    --model ${MODEL_NAME} \
    --max-model-len ${MAX_MODEL_LEN} \
    --tensor-parallel-size ${TENSOR_PARALLEL_SIZE} \
    --gpu-memory-utilization ${GPU_MEMORY_UTILIZATION} \
    --host 0.0.0.0 \
    --port 8002
