#include <math.h>
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
  if (argc!=2) return 2;
  const double center=91+strtoul(argv[1],0,10)%9;
  printf("#503e55 27 0.06 0.20 %.2f 117\n",center);
  printf("#745361 22 0.10 0.23 %.2f 117\n",center);
  printf("#b78671 18 0.12 0.28 %.2f 117\n",center);
  printf("#f6cf96 15 0.16 0.32 %.2f 117\n",center);
  printf("#ffe5af 11 0.18 0.33 %.2f 115\n",center-2);
  for (int i=0;i<5;++i)
    printf("#e8ac82 1 0.32 0.56 %.2f %d %.2f %d\n",center-9-i,130+i*4,center+9+i,130+i*4);
  return 0;
}
