param([Parameter(Mandatory=$true)][ValidateRange(0,2147483647)][int]$Seed)
$phase = $Seed % 7
$colors=@('#76739f','#aa86a6','#be89a6','#6b769e')
for($i=0; $i -lt 8; $i++){
    $y=164+6*$i
    $size=22+4*$i
    $x=99+[int](8*[Math]::Sin($i*1.7+$phase))
    $lo=$x-$size; $hi=$x+$size
    $fill=$colors[$i%4]
    "$fill 1.1 0.29 0.94 $lo $y $hi $y"
}
