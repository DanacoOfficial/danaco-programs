#!/bin/sh
# skill: sd-cpp
# danaco-id: danaco-id-0047
# program: sd-cpp
# plik: scripts/zestawy.sh
# Wczytaj przez „. $SKILL_DIR/scripts/zestawy.sh”: zmienne z kompletami plików modeli dla sd-cpp.
M=/danaco-nexus/danaco-programs/models/obraz
V=/danaco-nexus/danaco-programs/models/wideo
Z_IMAGE="--diffusion-model $M/z-image-turbo/z_image_turbo-Q8_0.gguf --vae $M/vae-flux/split_files/vae/ae.safetensors --llm $M/enkodery/Qwen3-4B-Q8_0.gguf"
FLUX2_KLEIN="--diffusion-model $M/flux2-klein-4b/flux-2-klein-4b-Q8_0.gguf --vae $M/flux2-vae/split_files/vae/flux2-vae.safetensors --llm $M/enkodery/Qwen3-4B-Q8_0.gguf"
CHROMA="--diffusion-model $M/chroma1-hd-gguf/Chroma1-HD-Q4_K_M.gguf --vae $M/vae-flux/split_files/vae/ae.safetensors --t5xxl $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf --model-args chroma_use_dit_mask=false"
KONTEXT="--diffusion-model $M/flux1-kontext-dev-gguf/flux1-kontext-dev-Q4_K_M.gguf --vae $M/vae-flux/split_files/vae/ae.safetensors --clip_l $M/enkodery/clip_l.safetensors --t5xxl $M/enkodery/t5-v1_1-xxl-encoder-Q8_0.gguf"
QWEN_IMAGE="--diffusion-model $M/qwen-image-2512/qwen-image-2512-Q4_K_M.gguf --vae $M/qwen-image-vae/split_files/vae/qwen_image_vae.safetensors --llm $M/enkodery/Qwen2.5-VL-7B-Instruct-Q4_K_M.gguf --lora-model-dir $M/qwen-image-2512-lightning"
SDXL_REALVIS="-m $M/sdxl-realvisxl-5/RealVisXL_V5.0_fp16.safetensors"
WAN22="--diffusion-model $V/wan2.2-ti2v-5b/Wan2.2-TI2V-5B-Q8_0.gguf --vae $V/wan2.2-ti2v-5b/VAE/Wan2.2_VAE.safetensors --t5xxl $V/enkodery/umt5-xxl-encoder-Q8_0.gguf"
ESRGAN_X4=/danaco-nexus/danaco-programs/models/esrgan/RealESRGAN_x4plus.pth
export M V Z_IMAGE FLUX2_KLEIN CHROMA QWEN_IMAGE SDXL_REALVIS KONTEXT WAN22 ESRGAN_X4
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sd-cpp` · danaco-id-0047 · plik `scripts/zestawy.sh`
