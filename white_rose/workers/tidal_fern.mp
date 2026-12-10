% Original botanical outline; MetaPost chooses points a fixed arc distance apart.
delimiters ();
path stem, leaflet;
numeric drift, reach, rise, phase;
pair root, tip;
drift := __DRIFT__-4;
stem := (74,276)..controls (85+drift,217) and (117+drift,121)..(104,44);
def report_path(expr p) =
    for j=0 step 1 until 39:
        show point (arctime ((arclength p)*j/40) of p) of p;
    endfor;
    show point (length p) of p;
enddef;
report_path(stem);
for i=0 step 1 until 5:
    phase := (19+12*i)/100;
    root := point (arctime ((arclength stem)*phase) of stem) of stem;
    reach := 52-6*i+__REACH__;
    rise := 39-3*i;
    for side=-1 step 2 until 1:
        tip := root+(side*reach,-rise);
        leaflet := root .. controls (root+(side*reach/2,-1)) and (tip+(side*3,15))
                       .. tip .. controls (tip+(-side*9,-12)) and (root+(side*reach/5,-29))
                       .. root;
        report_path(leaflet);
    endfor;
endfor;
end
