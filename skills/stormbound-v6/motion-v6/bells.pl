use strict;use warnings;
my @scale=(78,81,86,90,93,97,98,93,90,86,85,81,78,74);
for my $i(0..$#scale){
 my $t=$i<7?16+$i/6:18+($i-7)*0.43;
 print "$t $scale[$i] ",0.04+0.04*(1-$i/14)," ",sin($i*1.5),"\n";
}
