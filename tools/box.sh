#!/bin/bash
# Run retoc (UE5.8 fork) under Wine with no network. WORK = scratch folder holding retoc.exe and oo2core_9_win64.dll.
# Usage: WORK=/path/to/scratch box.sh <retoc args>   (game files appear as Z:\paks, scratch as Z:\work)
W=${WORK:?set WORK to a scratch folder}
P=${PAKS:-"$HOME/.local/share/Steam/steamapps/common/Conan Exiles/ConanSandbox/Content/Paks"}
mkdir -p "$W/home"
exec bwrap --die-with-parent --unshare-all --clearenv --ro-bind /usr /usr --ro-bind /etc /etc --ro-bind /opt/wine-staging /opt/wine-staging --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin --proc /proc --dev /dev --tmpfs /tmp --bind "$W" /work --ro-bind "$P" /paks --chdir /work --setenv PATH /usr/bin --setenv HOME /work/home --setenv WINEPREFIX /work/prefix --setenv WINEDEBUG -all --setenv WINEDLLOVERRIDES "mscoree,mshtml=" /usr/bin/wine /work/retoc.exe "$@"
