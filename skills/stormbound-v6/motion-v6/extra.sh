set -eu
java Flock.java >flight.dat
texlua wings.lua >wings.dat
tclsh dusk.tcl >dusk.dat
perl bells.pl >bells.dat
gcc -O3 -shared -fPIC water.c -lm -o water.so
