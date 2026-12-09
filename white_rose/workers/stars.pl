use strict;
use warnings;
my $seed=shift @ARGV; srand($seed);
for my $n (0..23) {
    my $x=7+int(rand(166)); my $y=12+int(rand(173));
    next if abs($x-95)<37 && abs($y-117)<38;
    my $size=$n%7==0 ? 1.6 : .65+rand(.55);
    my $color=$n%3==0 ? '#efd3ae' : '#91a5bc';
    my $start=.09+($n%9)*.045;
    printf "%s %.3f %.3f %.3f %d %d\n",$color,$size,$start,$start+.035,$x,$y;
}
