---
name: stable-diffusion-comfyui
description: ComfyUI API automation, txt2img workflow, LoRA loading, batch generation via Python
tags: [stable-diffusion, comfyui, sdxl, lora, image-generation, python, api]
tier: on-demand
version: 1.0.0
---

# Stable Diffusion ComfyUI — API Automation

## Install
```bash
pip install httpx
# ComfyUI running at http://127.0.0.1:8188
```

## API Client
```python
import uuid, httpx, asyncio
from pathlib import Path

COMFY_URL = 'http://127.0.0.1:8188'

async def queue_prompt(workflow: dict) -> str:
    async with httpx.AsyncClient() as c:
        payload = {'prompt': workflow, 'client_id': str(uuid.uuid4())}
        r = await c.post(f'{COMFY_URL}/prompt', json=payload)
        r.raise_for_status()
        return r.json()['prompt_id']

async def wait_for(prompt_id: str) -> dict:
    async with httpx.AsyncClient() as c:
        while True:
            r = await c.get(f'{COMFY_URL}/history/{prompt_id}')
            h = r.json()
            if prompt_id in h: return h[prompt_id]
            await asyncio.sleep(1.0)
```

## txt2img Workflow Builder
```python
import random

def build_txt2img(prompt, negative='blurry,low quality',
                  model='sd_xl_base_1.0.safetensors', w=1024, h=1024,
                  steps=20, cfg=7.0, seed=-1) -> dict:
    if seed == -1: seed = random.randint(0, 2**32-1)
    return {
        '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': model}},
        '2': {'class_type': 'CLIPTextEncode', 'inputs': {'text': prompt, 'clip': ['1', 1]}},
        '3': {'class_type': 'CLIPTextEncode', 'inputs': {'text': negative, 'clip': ['1', 1]}},
        '4': {'class_type': 'EmptyLatentImage', 'inputs': {'width': w, 'height': h, 'batch_size': 1}},
        '5': {'class_type': 'KSampler', 'inputs': {
            'model': ['1',0], 'positive': ['2',0], 'negative': ['3',0],
            'latent_image': ['4',0], 'seed': seed, 'steps': steps,
            'cfg': cfg, 'sampler_name': 'euler_ancestral', 'scheduler': 'karras', 'denoise': 1.0}},
        '6': {'class_type': 'VAEDecode', 'inputs': {'samples': ['5',0], 'vae': ['1',2]}},
        '7': {'class_type': 'SaveImage', 'inputs': {'images': ['6',0], 'filename_prefix': 'output'}},
    }

async def generate(prompt: str, out='./outputs') -> Path:
    workflow = build_txt2img(prompt)
    pid = await queue_prompt(workflow)
    result = await wait_for(pid)
    for _, node_out in result['outputs'].items():
        for img in node_out.get('images', []):
            async with httpx.AsyncClient() as c:
                r = await c.get(f'{COMFY_URL}/view', params=img)
                p = Path(out) / img['filename']
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(r.content); return p
```

## LoRA Loading
```python
# Add to workflow between CheckpointLoader and KSampler
'lora': {
    'class_type': 'LoraLoader',
    'inputs': {'model': ['1',0], 'clip': ['1',1],
               'lora_name': 'your_lora.safetensors',
               'strength_model': 0.8, 'strength_clip': 0.8}
}
# Then KSampler: 'model': ['lora', 0]
```

## Tips
- euler_ancestral + karras: creative tasks
- DPM++ 2M SDE + karras: photorealism
- CFG 5-8 for SDXL, 7-12 for SD 1.5
- Hires fix: upscale latent 1.5x with 0.5 denoise
- Batch: queue multiple prompts concurrently