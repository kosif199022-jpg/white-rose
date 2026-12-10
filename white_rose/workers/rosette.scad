// Original White Rose stencil. Input is the host-validated integer petals.
petals = 0;
flat = true;
module medallion() {
    union() {
        cylinder(h=2, r=30, $fn=72);
        translate([0,0,2]) cylinder(h=1, r1=30, r2=28, $fn=72);
    }
}
module cuts() {
    translate([0,0,-1]) cylinder(h=5,r=4.5,$fn=24);
    for (i=[0:petals-1])
        rotate([0,0,360*i/petals])
            translate([17,0,-1])
                scale([1.8,0.76,1]) cylinder(h=5,r=3.1,$fn=12);
}
module finished_model() {
    if (petals==0) medallion();
    else difference() { medallion(); cuts(); }
}
if (flat) projection(cut=false) finished_model();
else finished_model();
