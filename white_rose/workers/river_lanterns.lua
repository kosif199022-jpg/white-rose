-- Bundled Lua drawing recipe; no external modules or file access.
local seed = tonumber(arg[1])
local phase = (seed % 503) / 503 * math.pi * 2

local function emit(color, radius, starts, ends, points)
    local output = {color, string.format("%.5f %.5f %.5f", radius, starts, ends)}
    for _, point in ipairs(points) do
        output[#output + 1] = string.format("%.5f %.5f", point[1], point[2])
    end
    io.write(table.concat(output, " "), "\n")
end

for i=0,11 do
    local y = 185 + i * 9.8
    local x = 92 + math.sin(i * 0.68 + phase) * (9 + i * 2.8)
    local spread = 6.5 + i * 1.7
    local points = {}
    for j=0,12 do
        local a = j / 12
        points[#points + 1] = {x + spread*(2*a-1), y + math.sin(math.pi*a) * (1.2 + i*0.19)}
    end
    emit(i%3==0 and "#e0a377" or "#a67564", 0.65 + i*.09,
         .24 + i*.035, .52 + i*.036, points)
end

for i=0,3 do
    local x = 42 + i * 30 + 6 * math.sin(phase+i)
    local y = 164 + (i%2) * 9
    emit("#fcba77", 2.0, .44+i*.07, .60+i*.079, {{x,y+6}, {x-3,y+3}, {x,y}, {x+3,y+3}, {x,y+6}})
    emit("#ffe1a4", .85, .56+i*.065, .70+i*.078, {{x,y+2}, {x,y+4}})
end
