# Credits and build

Original project pixel artwork created with OpenAI image generation for Pixel Christmas and selected in project reviews. The reference video informed timing and composition. The recording itself is excluded. Preview backgrounds, example wishes and control text are replaceable. Original synthesized music and sound effects are stored as WAV files 79–85. To regenerate, run docs/generate_audio.py from the project root in a development environment with NumPy and SciPy.

Fonts are DejaVu Sans and DejaVu Serif. See DejaVu-LICENSE.txt. The Windows embeddable CPython distribution retains runtime/LICENSE.txt. pygame-ce uses LGPL 2.1 or later and remains a separate replaceable library. See LGPL-2.1.txt and the package metadata under runtime. Upstream sources and build instructions are available at https://github.com/pygame-community/pygame-ce/releases/tag/2.5.8 and https://pypi.org/project/pygame-ce/2.5.8/ .

To rebuild the Windows runtime, unpack https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip into runtime/. Use python -m pip download pygame-ce==2.5.8 --platform win_amd64 --python-version 312 --only-binary=:all: and unpack the wheel into runtime/. Put python312.zip, . and .. on three separate lines in runtime/python312._pth. The launcher was compiled with Zig 0.13.0 from the project root.

    zig cc -target x86_64-windows-gnu -Os -s -Wl,--subsystem,windows -o PixelChristmas.exe docs/launcher.c -luser32
