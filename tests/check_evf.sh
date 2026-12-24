#!/bin/sh
# Linux. From the checkout, run EDSDK_PATH=/path/to/EDSDK sh tests/check_evf.sh
# Use the real binding with a fake download and inert handles. No SDK session.
set -eu
case "$(uname -m)" in
    aarch64) arch=ARM64 ;;
    x86_64) arch=x86_64 ;;
    *) echo "Unsupported test architecture" >&2; exit 1 ;;
esac
lib="$EDSDK_PATH/Library/$arch"
out=build/evf-test
python3 setup.py build_ext --force --build-lib "$out" --build-temp "$out/obj"
mkdir -p "$out/mock/edsdk"
cp -r edsdk/constants edsdk/__init__.py "$out/mock/edsdk/"
g++ -shared -fPIC -DTARGET_OS_LINUX -I"$EDSDK_PATH/Header" \
    tests/fake_evf.cpp "$out/obj/edsdk/edsdk_python.o" "$out/obj/edsdk/edsdk_utils.o" \
    -Wl,--wrap=EdsDownloadEvfImage,--wrap=EdsRelease \
    -L"$lib" -Wl,-rpath,"$lib" -lEDSDK -o "$out/mock/edsdk/api.so"
EVF_TEST_MODULE="$out/mock/edsdk/api.so" PYTHONPATH="$out/mock" \
    python3 -B tests/evf_download.py
