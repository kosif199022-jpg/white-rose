package main

import (
 "fmt"
 "math"
 "os"
 "strconv"
)

func main() {
 if len(os.Args) != 2 { os.Exit(2) }
 n, err := strconv.Atoi(os.Args[1]); if err != nil { os.Exit(2) }
 shift := float64(n % 7)
 for i:=0; i<5; i++ {
  x:=float64(8+8*i)+shift
  top:=float64(60+17*i)
  fmt.Printf("#39686f %.2f 0.08 0.57 %.2f 314 %.2f %.2f %.2f %.2f\n",2.4-float64(i)*0.24,x,x+6,top+72,x+18,top)
  for j:=0; j<2; j++ {
   side:=float64(1-2*j)
   y:=top+22+float64(j*43)
   u:=x+math.Pow(float64(j+1),0.5)*9
   fmt.Printf("#66a79c 0.95 0.32 0.75 %.2f %.2f %.2f %.2f %.2f %.2f\n",u,y,u+side*8,y-11,u+side*14,y-15)
  }
 }
}
