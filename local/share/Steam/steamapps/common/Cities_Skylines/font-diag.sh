#!/usr/bin/env bash
set -u

for d in /run/host/fonts /usr/share/fonts; do
    printf '\n%s\n' "$d"
    ls -ld "$d" "$d/noto-cjk" 2>&1
    find -L "$d/noto-cjk" -maxdepth 1 -type f \
        \( -iname '*.ttc' -o -iname '*.otf' -o -iname '*.ttf' \) \
        -print 2>/dev/null | head -5
done
