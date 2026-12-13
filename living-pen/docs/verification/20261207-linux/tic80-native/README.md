# TIC-80 v1.4.1 bounded Linux native proof

The PNG contains indexed TIC-80 line/circle marks rendered using the official Linux x86-64 fantasy-console runtime. The cartridge uses a fixed generated Lua template, 96×96 Living Pen frame geometry, and native framebuffer read-back via pix and peek. Pillow only packages the resulting pixels into PNG. This tests one stroke, integer pixel brush footprints and two palette entries, not general cartridge import or a full Living Pen brush engine.

## Isolated optional profile

From Linux x86-64, choose a new private directory for this profile; do not install the runtime system-wide.

    extension_root="$(mktemp -d)"
    mkdir "$extension_root/tic80-native"
    cd "$extension_root/tic80-native"
    curl -fSLo runtime.zip https://github.com/nesbox/TIC-80/releases/download/v1.4.1/tic80-v1.4-linux.zip
    echo 'c46ea4fee2ca2dd1848fb7584f86717b22c448746b744ab19558ae78483c29bb  runtime.zip' | sha256sum -c
    unzip -p runtime.zip tic80 > tic80
    echo '2a28ec78a7bb8511e4809629e8a9531782ccd834a54eaf02807671e354754f30  tic80' | sha256sum -c
    chmod 0755 tic80

From the Living Pen repository, test with:

    LIVING_PEN_TIC80_PROFILE="$extension_root/tic80-native" PYTHONPATH=engine python -m unittest discover -s engine -p test_living_pen_workforce_dec7_tic80.py

The executable dynamically uses its upstream Linux shared-library dependencies. No display, GPU, sound device, internet, or third-party cartridge is used by the probe.
