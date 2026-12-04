-- Shared test helper for smithy.model: renders a Model as golden listing text
-- and reads fixture and golden files relative to the package root.
--
-- It is a Lua file because the bundled runner resolves helpers from tests/ on
-- package.path, and the smithy-model manifest names src as its only include
-- root, so a checked helpers/golden.nupp could not be required by a suite.
local json = require("serde.json")

local golden = {}

-- Renders one decoded JSON document with sorted object keys.
local function document(value)
    if value == json.NULL then
        return "null"
    end
    local kind = type(value)
    if kind == "string" then
        return json.encodevalue(value)
    elseif kind == "number" then
        if value == math.floor(value) and value > -2 ^ 53 and value < 2 ^ 53 then
            return string.format("%d", value)
        end
        return string.format("%.17g", value)
    elseif kind == "boolean" then
        return tostring(value)
    elseif kind == "table" then
        local parts = {}
        if json.isarray(value) then
            for index = 1, #value do
                parts[index] = document(value[index])
            end
            return "[" .. table.concat(parts, ",") .. "]"
        end
        local keys = {}
        for key in pairs(value) do
            keys[#keys + 1] = key
        end
        table.sort(keys)
        for index, key in ipairs(keys) do
            parts[index] = json.encodevalue(key) .. ":" .. document(value[key])
        end
        return "{" .. table.concat(parts, ",") .. "}"
    end
    return "<" .. kind .. ">"
end

golden.document = document

local function traits(lines, indent, map)
    for _, id in ipairs(map.order) do
        lines[#lines + 1] = indent .. "trait\t" .. id .. "\t" .. document(map.values[id])
    end
end

-- One line per shape in iterate order (kind, ID, comma-joined member names),
-- then its traits, then each member with its target and traits.
function golden.render(model)
    local lines = {}
    for _, shape in ipairs(model:iterate()) do
        local names = {}
        for index, member in ipairs(shape.members) do
            names[index] = member.name
        end
        lines[#lines + 1] = shape.kind
            .. "\t"
            .. shape.id:tostring()
            .. "\t"
            .. table.concat(names, ",")
        traits(lines, "\t", shape.traits)
        for _, member in ipairs(shape.members) do
            lines[#lines + 1] = "\tmember\t" .. member.name .. "\t" .. member.target:tostring()
            traits(lines, "\t\t", member.traits)
        end
    end
    return table.concat(lines, "\n") .. "\n"
end

-- Reads a file under tests/fixtures or tests/golden; raises naming the path.
function golden.read(relative)
    local file = io.open(relative, "rb")
    if file == nil then
        error("missing fixture: " .. relative, 2)
    end
    local text = file:read("*a")
    file:close()
    return text
end

-- Returns the first line where two listings differ, for an assertion message.
function golden.firstdifference(actual, expected)
    local a, e = {}, {}
    for line in (actual .. "\n"):gmatch("([^\n]*)\n") do
        a[#a + 1] = line
    end
    for line in (expected .. "\n"):gmatch("([^\n]*)\n") do
        e[#e + 1] = line
    end
    for index = 1, math.max(#a, #e) do
        if a[index] ~= e[index] then
            return string.format(
                "line %d: got %q, want %q",
                index,
                tostring(a[index]),
                tostring(e[index])
            )
        end
    end
    return nil
end

return golden
