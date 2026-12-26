#!/bin/sh
# gosu <compte> <commande…> : quitte le compte root, puis cède la place à la commande
compte="$1"
shift
exec setpriv --reuid="$compte" --regid="$compte" --init-groups -- "$@"
