-- Shared test helper for Smithy errorfile cases: a model file X.json, or a
-- directory X/ of *.json files loaded in name order, beside X.errors, which
-- lists the expected events one per line as
--
--   [SEVERITY] shape.id#OrDash: message | EventId
--
-- An event matches when the severity is equal, the actual id contains the
-- expected id (equal, or a dotted child of it), the shape ID is equal ("-"
-- means none), and the actual message starts with the expected one. These are
-- the rules of Smithy's SmithyTestCase, so the shared Smithy cases run here as
-- they do in the Java and Rust implementations.
local errorfiles = {}

local PATTERN = "^%[(%u+)%] (%S+): ?(.-) | ([^|]+)$"

local function names(directory)
    local entries, reason = os.list(directory)
    if entries == nil then
        error("cannot list " .. directory .. ": " .. tostring(reason))
    end
    local out = {}
    for name in entries do
        out[#out + 1] = name
    end
    table.sort(out)
    return out
end

local function exists(path)
    local file = io.open(path, "rb")
    if file == nil then
        return false
    end
    file:close()
    return true
end

local function readall(path)
    local file = io.open(path, "rb")
    if file == nil then
        error("cannot read " .. path)
    end
    local text = file:read("*a")
    file:close()
    return text
end

-- Parses an .errors file into {severity, shape, message, id} entries.
function errorfiles.parse(text, path)
    local events = {}
    for line in (text .. "\n"):gmatch("([^\n]*)\n") do
        line = line:gsub("\r$", "")
        if line:match("%S") then
            local severity, shape, message, id = line:match(PATTERN)
            if severity == nil then
                error(path .. ": not an event line: " .. line)
            end
            events[#events + 1] =
                { severity = severity, shape = shape, message = message, id = id:gsub("%s+$", "") }
        end
    end
    return events
end

-- Returns every case under directory, by name: {name, paths, expected}.
function errorfiles.cases(directory)
    local out = {}
    for _, name in ipairs(names(directory)) do
        local base = name:match("^(.+)%.errors$")
        if base ~= nil then
            local paths = {}
            local file = directory .. "/" .. base .. ".json"
            if exists(file) then
                paths[1] = file
            else
                for _, member in ipairs(names(directory .. "/" .. base)) do
                    if member:match("%.json$") then
                        paths[#paths + 1] = directory .. "/" .. base .. "/" .. member
                    end
                end
            end
            local errors = directory .. "/" .. name
            out[#out + 1] =
                { name = base, paths = paths, expected = errorfiles.parse(readall(errors), errors) }
        end
    end
    return out
end

local function matches(expected, actual)
    local shape = actual.shapeId ~= nil and actual.shapeId:tostring() or "-"
    return expected.severity == actual.severity
        and actual:containsId(expected.id)
        and expected.shape == shape
        and actual.message:sub(1, #expected.message) == expected.message
end

local function describe(event)
    local shape = event.shapeId ~= nil and event.shapeId:tostring() or "-"
    return "[" .. event.severity .. "] " .. shape .. ": " .. event.message .. " | " .. event.id
end

-- Returns the expected lines no actual event matches and the actual events
-- that match no expected line, SUPPRESSED events excepted, as text lines.
function errorfiles.compare(expected, actual)
    local missing, extra = {}, {}
    for _, want in ipairs(expected) do
        local found = false
        for _, event in ipairs(actual) do
            if matches(want, event) then
                found = true
                break
            end
        end
        if not found then
            missing[#missing + 1] = "["
                .. want.severity
                .. "] "
                .. want.shape
                .. ": "
                .. want.message
                .. " | "
                .. want.id
        end
    end
    for _, event in ipairs(actual) do
        local found = event.severity == "SUPPRESSED"
        for _, want in ipairs(expected) do
            if found then
                break
            end
            found = matches(want, event)
        end
        if not found then
            extra[#extra + 1] = describe(event)
        end
    end
    return missing, extra
end

return errorfiles
