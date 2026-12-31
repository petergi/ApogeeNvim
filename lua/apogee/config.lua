-- The CLI stores data only. Private local.lua is the final trusted override.
local options = {
  ai = false,
  orbit = true,
  auto_install = true,
  skip_packs = {},
}

-- A pack can belong to multiple workspaces. Keep it while any owner needs it.
local groups = {
  lua = { "lua" },
  python = { "python" },
  rust = { "rust", "toml" },
  go = { "go" },
  dotnet = { "cs", "xml" },
  cpp = { "cpp" },
  swift = { "swift" },
  web = { "typescript", "vue", "biome", "json", "html-css", "graphql" },
  devops = { "bash", "docker", "yaml", "toml", "xml", "json", "helm" },
  docs = { "markdown" },
  games = { "games" },
  java = { "java" },
  kotlin = { "kotlin" },
  sql = { "sql" },
}

local function valid(prefs)
  if type(prefs) ~= "table" then return false end
  for key, value in pairs(prefs) do
    if key == "ai" or key == "orbit" or key == "auto_install" then
      if type(value) ~= "boolean" then return false end
    elseif key == "colorscheme" then
      if type(value) ~= "string" or value == "" then return false end
    elseif key == "skip_packs" then
      if type(value) ~= "table" or not vim.islist(value) then return false end
      for _, name in ipairs(value) do
        if type(name) ~= "string" then return false end
      end
    else
      return false
    end
  end
  return true
end

local function read_managed(file)
  local data = vim.json.decode(table.concat(vim.fn.readfile(file), "\n"))
  assert(type(data.enabled) == "table" and vim.islist(data.enabled))
  local packs = {}
  for _, group in ipairs(data.enabled) do
    for _, name in ipairs(groups[group]) do
      packs[name] = true
    end
  end
  local selected = {
    ai = data.ai,
    orbit = data.orbit,
    auto_install = data.auto_install,
    colorscheme = data.colorscheme,
  }
  assert(valid(selected))
  assert(vim.tbl_contains({ "astrotheme", "rose-pine", "catppuccin" }, selected.colorscheme))
  return selected, packs
end

local packs
local file = vim.fs.joinpath(vim.fn.stdpath "state", "manager", "preferences.json")
if vim.fn.filereadable(file) == 1 then
  local ok, prefs, enabled = pcall(read_managed, file)
  if ok then
    options = vim.tbl_extend("force", options, prefs)
    packs = enabled
  else
    packs = {}
    options.auto_install = false
    vim.notify("ApogeeNvim: invalid managed preferences. Check apogee doctor.", vim.log.levels.WARN)
  end
end

file = vim.fs.joinpath(vim.fn.stdpath "config", "local.lua")
if vim.fn.filereadable(file) == 1 then
  local ok, prefs = pcall(dofile, file)
  if ok and valid(prefs) then
    options = vim.tbl_extend("force", options, prefs)
  else
    options.auto_install = false
    vim.notify(
      "ApogeeNvim: invalid local.lua. Check local.example.lua. Mason provisioning paused.",
      vim.log.levels.WARN
    )
  end
end

options.managed = packs ~= nil
function options.pack(name)
  if vim.tbl_contains(options.skip_packs, name) then return false end
  if packs then return packs[name] == true end
  -- Preserve the original profile for checkouts installed before the manager.
  return name ~= "java" and name ~= "kotlin" and name ~= "sql"
end

function options.selection()
  local selected = {}
  for _, names in pairs(groups) do
    for _, name in ipairs(names) do
      if options.pack(name) then selected[name] = true end
    end
  end
  if options.ai then selected.ai = true end
  return table.concat(vim.fn.sort(vim.tbl_keys(selected)), ",")
end

return options
