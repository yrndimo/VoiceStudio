# Small NVIDIA GPUs (4–8 GB VRAM)

Laptop cards such as the RTX 4050/4060 (6–8 GB), RTX 3050 (4–6 GB) and
GTX 1660 (6 GB) run VoiceStudio well, provided only one large model is on the
GPU at a time. This page lists what the app already does for you and the few
choices that are yours.

## What happens automatically

You don't need to configure any of these:

- **One generation at a time.** The GPU pool budgets about 5 GB per worker, so a
  card under 10 GB always runs one job at a time (`OMNIVOICE_GPU_WORKERS`,
  [performance](../performance.md#knobs-you-can-actually-turn)).
- **One speech engine resident.** Switching engines unloads the previous one
  (`OMNIVOICE_SINGLE_ENGINE_RESIDENT=1`).
- **Room for transcription.** Before a dub transcribes, the speech model is moved
  to system RAM unless more than 8 GB of VRAM is free, then moved back.
- **Room for generation.** When less than 2 GB of VRAM is free, idle memory (the
  dictation model, cached voice prompts, allocator caches) is released before a
  generation (`OMNIVOICE_FREE_VRAM_BEFORE_GENERATE=auto`).
- **Transcription precision.** If VRAM is short when Whisper loads, it falls back
  to a lighter precision instead of failing (`OMNIVOICE_ASR_VRAM_PREFLIGHT=1`).
- **No `torch.compile` without Triton.** The standard Windows install has no
  Triton, so the built-in model runs in eager mode and cannot hit the compile
  out-of-memory error.

## Choices that help on 6 GB

| Task | Recommendation |
|---|---|
| Voice cloning and design | **OmniVoice** (the default) fits a 6 GB card with nothing else loaded. If generations fail with out-of-memory or slow to a crawl, switch to **OmniVoice GGUF**: same model, ~945 MB (Q8_0) or ~659 MB (Q4_K_M) ([omnivoice-gguf](../engines/omnivoice-gguf.md)). |
| Light, fast narration | **Supertonic-3**, **KittenTTS** or **PocketTTS** run on the CPU and leave the GPU free. |
| Transcription and dubbing | The default `large-v3-turbo` needs 3.6 GB free. For long videos, choose **medium** (3.5 GB) or **small** (2.5 GB) in **Model Catalogue → ASR** ([pytorch-whisper](../engines/pytorch-whisper.md)). |
| Dictation beside generation | Turn on **Settings → Performance & Device → Memory management → Offload to RAM after generation** so the speech model leaves the GPU between takes ([performance](../performance.md#offload-to-ram-after-generation)). |
| Engines to avoid | VoxCPM2 (~8 GB), dots.tts (~9 GB), MOSS-TTS v1.5 (~16 GB) and ACE music (~10.6 GB of weights) exceed a 6 GB card; on such a card they run on the CPU or not at all ([engines](../engines/README.md#choosing-by-job-and-hardware)). For dots.tts, the [audio.cpp](../engines/audio-cpp.md#dotstts) build (~3 GB) fits. |
| Optional engines with Triton | If an engine such as IndexTTS 2.5 fails while compiling kernels, turn on **Settings → Performance → Disable torch.compile** ([Windows](windows.md#torch-compile-oom)). |

## Windows: out-of-memory instead of a silent slowdown

When VRAM runs out, the NVIDIA driver on Windows can spill into shared system
memory. Nothing fails, but a generation becomes several times slower and may
reach the time budget. If you would rather get a clear out-of-memory error
(and then pick a smaller model as above), open **NVIDIA Control Panel →
Manage 3D settings → Program Settings**, add the `python.exe` that VoiceStudio
runs, and set **CUDA – Sysmem Fallback Policy** to **Prefer No Sysmem
Fallback**. The setting exists on drivers 536.40 and newer.

On a laptop, plug in the charger: on battery the GPU often runs at a fraction
of its clock.

## Optional: tighter memory settings

The defaults suit most cards. If you share the GPU with other programs (a game,
a browser with hardware acceleration, another AI tool), these lines in the
per-user env file free memory sooner. The file is
`%USERPROFILE%\.config\omnivoice\env` on Windows and `~/.config/omnivoice/env`
on macOS and Linux; the backend reads it at start.

```ini
# Unload the speech model after 5 idle minutes instead of 15.
OMNIVOICE_IDLE_TIMEOUT_S=300
# Release idle GPU memory before every generation, not only when below 2 GB free.
OMNIVOICE_FREE_VRAM_BEFORE_GENERATE=always
# Move the speech model to system RAM after each generation.
OMNIVOICE_OFFLOAD_AFTER_GENERATION=1
```

Each line costs some speed: the model reloads (a few seconds) the next time it
is used. Remove a line to return to the default.

## Checking what is using the GPU

Run `nvidia-smi` in a terminal while VoiceStudio is open: the `python.exe`
processes are the backend and any engine sidecars. To free everything at once,
use **Unload all + flush** in the top toolbar
([performance](../performance.md#flush-caches--unload-resident-model)).
