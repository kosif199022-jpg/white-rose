import nodebox.graphics.Path;
import nodebox.graphics.Point;
public final class Probe {
 public static void main(String[] args){
  for(int i=0;i<=32;i++){
   double t=i/32.0;
   Point p=Path.curvePoint(t, .08,.74, .24,.05, .71,.91, .93,.32);
   System.out.println(p.x+" "+p.y);
  }
 }
}
