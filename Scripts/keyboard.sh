#! /usr/bin/bash
DIR="$(dirname "$(readlink -f "$0")")"
"$DIR/dtv2/bin/dtv2reader" "$DIR/.dtv2change"
