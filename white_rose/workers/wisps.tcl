set seed [lindex $argv 0]
for {set j 0} {$j < 5} {incr j} {
    set col [lindex {#a58eaa #8e8cad #b3a5b8 #928bb2 #777e9e} $j]
    set row [list $col [expr {1.0+0.45*($j%2)}] [expr {.20+$j*.064}] [expr {.64+$j*.058}]]
    for {set i 0} {$i <= 13} {incr i} {
        set x [expr {7+$i*12}]
        set y [expr {38+$j*9 + 7*sin($i*.36+$j*.9+($seed%31)*.047)}]
        lappend row $x [format %.3f $y]
    }
    puts [join $row " "]
}
