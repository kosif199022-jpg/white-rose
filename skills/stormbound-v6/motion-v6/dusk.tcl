for {set n 0} {$n<96} {incr n} {
 set u [expr {$n/95.0}]
 set a [expr {$u*$u*(3-2*$u)}]
 puts "[expr {1.052+0.115*$a}] [expr {-0.043*$a}] [expr {0.25+0.68*$a+0.04*sin(19*$u)}]"
}
