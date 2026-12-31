# Generation backend status

Implemented experimental adapter: public Hugging Face LTX-Video distilled Gradio Space.
- Space URL: https://huggingface.co/spaces/Lightricks/ltx-video-distilled
- Public Space may queue/rate-limit/pause; no availability guarantee.
- Five short text-to-video clips are generated sequentially, then concatenated with FFmpeg.
- No full reference-image research/collection or image-to-video stage yet.
- No natural audio pack/mixer yet; output currently silent.
- Long format is blocked rather than pretending 10–12 minutes can be generated.
- Remote generation was not executable from this coding environment, so live end-to-end success is not verified.
