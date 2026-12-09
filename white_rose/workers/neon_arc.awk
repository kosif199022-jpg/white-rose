BEGIN {
  cx=92+seed%7; cy=125
  c[0]="#fac998"; c[1]="#eb9e98"; c[2]="#b17ba5"; c[3]="#6d6fa6"
  for(j=0;j<4;j++) {
    printf "%s %.3f %.3f %.3f",c[j],3.2-j*.53,.08+j*.08,.48+j*.08
    r=20+j*11
    for(i=0;i<=38;i++) {
      a=6.283185307*i/38
      printf " %.3f %.3f",cx+r*cos(a),cy+r*sin(a)*.91
    }
    printf "\n"
  }
  for(j=0;j<10;j++){
    x=11+(seed+51*j)%158; y=28+(seed+17*j)%62
    printf "#dfb4b5 .9 .24 .45 %d %d\n",x,y
  }
}
