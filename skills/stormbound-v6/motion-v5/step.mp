delimiters ();
path limb;
limb := (0,0)..controls (.08,.24) and (.12,1)..(.4,1)..controls (.8,1) and (.95,.18)..(1,0);
for j=0 step 1 until 100:
  write decimal(xpart(point (2*j/100) of limb)) & " " & decimal(ypart(point (2*j/100) of limb)) to "stride.dat";
endfor
end
