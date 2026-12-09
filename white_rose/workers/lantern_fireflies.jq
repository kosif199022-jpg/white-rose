# jq emits the ten glowing marks in the shared stroke format.
range(0; 10) as $i |
  (($seed % 401 + $i * 37) % 142 + 19) as $x |
  (($seed % 239 + $i * 29) % 222 + 36) as $y |
  (($i * .021) + .32) as $start |
  ["#ffd78b", (0.8 + ($i % 3)*.35), $start, ($start + .16),
    $x, $y, ($x+2), ($y-2), ($x+4), $y] | map(tostring) | join(" ")
