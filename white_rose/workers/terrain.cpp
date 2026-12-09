#include <cstdlib>
#include <cstdio>
#include <cmath>
int main(int argc,char**argv) {
  if (argc!=2) return 2;
  const auto seed=std::strtoul(argv[1],nullptr,10);
  const auto phase=(seed%29)*0.08;
  const char* colors[]={"#3e5369","#304759","#21394c"};
  for(int layer=0;layer<3;++layer) {
    for(int band=0;band<6;++band) {
      const double t=(band+1)/6.0;
      std::printf("%s 9 %.2f %.2f",colors[layer],layer*.09,layer*.09+.32);
      for(int x=0;x<=180;x+=15) {
        const double ridge=213+layer*26+std::sin(x*.041+layer+phase)*17+std::sin(x*.087+phase)*6;
        std::printf(" %d %.4f",x,ridge+(t-.16)*(318-ridge));
      }
      std::puts("");
    }
  }
}
