# Web V2 verification

- Original release ZIP SHA-256: `8532087d690b09123fff65f7e8fd8d65a17358b0a2c054d66714a43258fddc3e` (unchanged).
- All 83 copied original runtime files (images, original audio, fonts, data, art.py, game.py, story.py) matched byte-for-byte. See ORIGINAL_SHA256.txt.
- Original desktop suite: 12/12 pass. Flask web suite: 7/7 pass. Packaged asset bytes verified against source.
- Chromium desktop browser: WebAssembly initialized and original 400×450 canvas rendered; two gifts completed, blue gift story finish option used (original skip; actual score remains zero), original finale and custom letter reached, receiver/sender and custom text displayed, finish panel became visible. Browser progress stored with all three gifts and final=true.
- Chromium emulated mobile 390×844, DPR 2: browser startup, responsive 374×420 display, taps on original gifts and buttons, two gifts completed and run menu opened. See browser-verification screenshots.
- This environment proxies CDN requests during browser verification; regular recipients need direct internet access to the pygame-web CDN. Physical phone/tablet and actual PythonAnywhere deployment not yet tested. Audio files are identical, but actual speaker output and different iOS/Safari versions not tested. Pygbag browser pygame-ce 2.5.7 differs from bundled desktop 2.5.8.
