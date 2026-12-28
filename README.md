# odds-machine
Films made from simulations. One folder per episode; `printer` is the first one for the One Red Dot channel.

To rebuild an episode you need Python with `numpy pillow soundfile kokoro-onnx`, ffmpeg, and a folder ASSETS holding:

- `kokoro.onnx` and `voices.bin`: `kokoro-v1.0.int8.onnx` and `voices-v1.0.bin` from the [kokoro-onnx release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)
- `font.ttf`: [Space Grotesk](https://github.com/google/fonts/tree/main/ofl/spacegrotesk)

Then, inside the episode folder: `python make.py ASSETS` and `python thumbnail.py ASSETS`.
