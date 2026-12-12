-- Cubic Bezier lobes in local wing coordinates
local lobes={
 {{0,0},{.18,-.65},{1.13,-1.10},{1,-.67},{.93,-.20},{.74,.00},{0,.06}},
 {{0,.02},{.48,-.21},{.97,.13},{.63,.39},{.28,.77},{.09,.32},{0,.02}}}
for k,v in ipairs(lobes) do
 for i=0,40 do
  local j=i<20 and 1 or 4
  local t=(i-(j-1)*20/3)/20
  local function coord(d)
   return (1-t)^3*v[j][d]+3*t*(1-t)^2*v[j+1][d]+3*t*t*(1-t)*v[j+2][d]+t^3*v[j+3][d]
  end
  print(k,coord(1),coord(2))
 end
end
