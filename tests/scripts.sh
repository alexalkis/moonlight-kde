#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -eu
cd "$(dirname "$(realpath "$0")")/.."
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
export HOME=$home XDG_DATA_HOME=$home/share
# No helper may reach the login session, even on regression.
for command in sudo plasma-apply-lookandfeel dbus-update-activation-environment; do
    printf '%s\n' '#!/bin/bash' 'touch "$HOME/unexpected"' 'exit 1' > "$home/$command"
    chmod +x "$home/$command"
done
export PATH="$home:/usr/bin:/bin"
for option in --session --desktop; do
    if ./try.sh "$option"; then exit 1; else test "$?" = 2; fi
done
mkdir -p "$XDG_DATA_HOME/icons/other"
for option in '--uninstall --home' '--home --uninstall' '--uninstall'; do
    dir=$XDG_DATA_HOME/plasma/look-and-feel/moonlight/contents
    mkdir -p "$dir"
    if [[ $option != --uninstall ]]; then echo widgetStyle=Moonlight > "$dir/defaults"; fi
    ./install.sh $option
    test ! -e "$dir"
    test -d "$XDG_DATA_HOME/icons/other"
done
test ! -e "$home/unexpected"
