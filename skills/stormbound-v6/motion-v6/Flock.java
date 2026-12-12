import java.util.*;
import static java.lang.Math.*;
class Flock {
 static double ease(double t){t=max(0,min(t,1));return t*t*(3-2*t);}
 public static void main(String[] args){
 Locale.setDefault(Locale.ROOT);
 Random rng=new Random(519);
 for(int i=0;i<21;i++){
 double phase=i==0?0:rng.nextDouble()*6.28,dy=rng.nextDouble()*370-170,dx=rng.nextDouble()*290-145;
 double rate=2.25+1.5*rng.nextDouble(),delay=i==0?0:rng.nextDouble()*.95;
 for(int n=0;n<144;n++){
 double t=n/24.,u=t-2,ax=t-delay;
 double a=ease(ax/1.85),b=ease((u+.25-delay)/4.25);
 double flap=sin(rate*2*PI*t+phase+0.7*sin(5*t)),bank=.31*sin(3*t+phase);
 double x,y,size,z;
 if(u<0){
 x=-a*(i==0?260:100+dx*2.9)+a*67*sin(5*t+phase);
 y=-75-a*(i==0?208:225+dy)+a*34*cos(6*t+phase);
 size=ease(ax/.4)*(i==0?127:31+10*sin(phase));z=0;
 }else{
 z=1+3*b;
 x=540+950*b+((i==0?0:dx)+148*sin(u*2.7+phase))/sqrt(z);
 y=355+105*b+((i==0?0:dy)+110*cos(3*u+phase))/sqrt(z)-84*sin(b*PI);
 size=(i==0?111:51+23*cos(phase))/z;
 }
 System.out.printf("%d %d %.4f %.4f %.3f %.4f %.4f%n",n,i,x,y,size,flap,bank);
 }}}
}
