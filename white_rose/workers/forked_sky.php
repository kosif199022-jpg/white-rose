<?php
// Branches start exactly on a sample of the main discharge.
mt_srand((int)$argv[1], MT_RAND_MT19937);
$trunk = [];
for ($branch = 0; $branch < 7; $branch++) {
    $start = 3 + 4 * $branch;
    [$x, $y] = $branch ? $trunk[$start] : [92, 2];
    $points = [];
    $count = $branch ? 13 : 43;
    for ($i = 0; $i < $count; $i++) {
        if (!$branch) $trunk[] = [$x, $y];
        $points[] = sprintf("%.3f %.3f", $x, $y);
        $x += mt_rand(-60, 60)/10 + ($branch ? ($branch%2 ? 4 : -4) : 0);
        $x = max(1, min(179, $x));
        $y += $branch ? mt_rand(10, 50)/10 : 5;
    }
    $on = $branch ? $start / 50 : 0;
    printf("#dcf5ff %.2f %.3f %.3f %s\n", $branch ? 0.65 : 1.5, $on,
        $branch ? $on + 0.26 : 0.84, implode(" ", $points));
}
