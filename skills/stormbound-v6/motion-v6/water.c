#include <math.h>
#include <stdint.h>
void surface(uint8_t *src,uint8_t *dst,int w,int h,double t){
 for(int y=0;y<h;y++){
  double v=(double)y/h;
  double a=sin(0.17*y-5*t)+.55*sin(.043*y+2*t)+.3*sin(.52*y-8*t);
  for(int x=0;x<w;x++){
   double f=sin(.014*x+.08*y-3*t);
   int xx=fmin(w-1,fmax(0,x+v*12*(a+.45*f)));
   int yy=fmin(h-1,fmax(0,y+v*3*(a+f)));
   for(int c=0;c<3;c++)dst[3*(y*w+x)+c]=src[3*(yy*w+xx)+c];
  }
 }
}
