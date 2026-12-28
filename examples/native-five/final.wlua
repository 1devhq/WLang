local function increment_by(n)
    return function(x) return x + n end
end
local value = assert(math.tointeger(io.read("*n")))
local steps = {1, 2, 3}
for _, step in ipairs(steps) do
    assert(value <= math.maxinteger - step)
    value = increment_by(step)(value)
end
print(value)
