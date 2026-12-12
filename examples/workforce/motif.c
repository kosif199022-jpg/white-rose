#include <libfive.h>
#include <locale.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static libfive_tree allocated[128];
static size_t n;
static libfive_tree keep(libfive_tree t) {
    if (!t || n == sizeof(allocated) / sizeof(*allocated)) exit(2);
    return allocated[n++] = t;
}
static libfive_tree C(float v) {return keep(libfive_tree_const(v));}
static libfive_tree U(const char *op, libfive_tree a) {
    int i=libfive_opcode_enum(op);
    if (i<0) exit(3);
    return keep(libfive_tree_unary(i,a));
}
static libfive_tree B(const char *op, libfive_tree a, libfive_tree b) {
    int i=libfive_opcode_enum(op);
    if (i<0) exit(4);
    return keep(libfive_tree_binary(i,a,b));
}
static libfive_tree circle(libfive_tree x, libfive_tree y,float cx,float cy,float r) {
    libfive_tree dx=B("sub",x,C(cx)),dy=B("sub",y,C(cy));
    return B("sub",B("add",U("square",dx),U("square",dy)),C(r*r));
}
int main(void) {
    setlocale(LC_NUMERIC,"C");
    libfive_tree x=keep(libfive_tree_x()),y=keep(libfive_tree_y());
    libfive_tree f=B("max",circle(x,y,0,0,1),U("neg",circle(x,y,0,0,.54)));
    for(int i=0;i<6;i++) {
        double th=(double)i*1.047197551196597746;
        f=B("min",f,circle(x,y,1.59*cos(th),1.59*sin(th),.29));
    }
    libfive_region2 region={{-2,2},{-2,2}};
    libfive_contours* cs=libfive_tree_render_slice(f,region,0,100);
    if (!cs || cs->count != 8) return 5;
    printf("[");
    for (size_t i=0;i<cs->count;i++) {
        unsigned count=cs->cs[i].count;
        if (count<12 || count>2048) {fprintf(stderr,"bad contour count %u\n",count); return 6;}
        printf("%s[",i?",":"");
        for (size_t j=0;j<count;j++) {
            libfive_vec2 p=cs->cs[i].pts[j];
            if(!isfinite(p.x)||!isfinite(p.y)) return 7;
            printf("%s[%.8f,%.8f]",j?",":"",p.x,p.y);
        }
        printf("]");
    }
    puts("]");
    libfive_contours_delete(cs);
    while (n) libfive_tree_delete(allocated[--n]);
    return 0;
}
