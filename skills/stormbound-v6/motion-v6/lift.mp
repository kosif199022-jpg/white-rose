delimiters ();
path arm;
arm := (0,0)..controls (0,-.07) and (.23,-.09)..(.38,.12)..controls (.55,.44) and (.6,1.06)..(.79,1.04)..controls (.91,1.01) and (.94,.99)..(1,1);
for j=0 step 1 until 100:
  write decimal(ypart(point (3*j/100) of arm)) to "lift.dat";
endfor
end
