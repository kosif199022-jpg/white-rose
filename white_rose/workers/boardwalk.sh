#!/usr/bin/env bash
set -eu
phase=$(($1 % 9))
for ((i=0; i<7; i++)); do
  x=$((25 + 22*i))
  to=$((74 + 5*i + phase))
  printf '#435276 1.4 0.16 0.73 %d 319 %d 205\n' "$x" "$to"
done
for ((i=0; i<7; i++)); do
  lift=$((i*i*2+7))
  y=$((203+lift))
  left=$((70 - i*i))
  right=$((111 + i*i))
  printf '#6d6d9a 1.0 0.30 0.86 %d %d %d %d\n' "$left" "$y" "$right" "$y"
done
