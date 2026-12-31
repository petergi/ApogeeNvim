-- ApogeeNvim's start screen and discovery menus share the same actions.
local function guides() return require "apogee.guides" end

local logo = {
  [[    ___    ____  ____  __________________]],
  [[   /   |  / __ \/ __ \/ ____/ ____/ ____/]],
  [[  / /| | / /_/ / / / / / __/ __/ / __/]],
  [[ / ___ |/ ____/ /_/ / /_/ / /___/ /___]],
  [[/_/  |_/_/    \____/\____/_____/_____/]],
}

-- Resolve the running profile's versions only when the dashboard is drawn.
local function header()
  local file = vim.fs.joinpath(vim.fn.stdpath "config", "VERSION")
  local ok, lines = pcall(vim.fn.readfile, file, "", 1)
  local version = ok and vim.trim(lines[1] or "") or ""
  local apogee = version ~= "" and "v" .. version or "unknown"
  local astro = require("astronvim").version() or "unknown"

  -- Snacks centers each row independently. Keep the same width across the
  -- slanted letters and balance the version on the middle row with a left inset.
  local rows = vim.tbl_map(function(line) return line .. (" "):rep(#logo[1] - #line) end, logo)
  rows[3] = (" "):rep(#apogee) .. rows[3]
  return {
    align = "center",
    padding = 1,
    text = {
      { table.concat(rows, "\n", 1, 3), hl = "header" },
      { apogee, hl = "Comment" },
      { "\n" .. table.concat(rows, "\n", 4) .. "\nNvim ", hl = "header" },
      { "v" .. tostring(vim.version()), hl = "Comment" },
      { "  ·  AstroNvim ", hl = "header" },
      { astro, hl = "Comment" },
    },
  }
end

local entries = {
  { "m", "pt", "Mason tools", "Package", function() guides().tools() end },
  { "p", "pe", "Plugin explorer", "List", function() guides().plugins() end },
  { "b", "pk", "Keybindings", "Search", function() guides().bindings() end },
  { "d", "pd", "Documentation", "DefaultFile", function() guides().documents() end },
  { "l", "pl", "Language guides", "Bookmarks", function() guides().documents(true) end },
  { "h", "ph", "Apogee health", "ActiveLSP", function() vim.cmd "checkhealth apogee" end },
}

if require("apogee.config").orbit then
  local function orbit()
    local manager = vim.fs.joinpath(vim.fs.dirname(vim.fn.stdpath "config"), "apogee", "bin", "apogee")
    if vim.fn.executable(manager) ~= 1 then
      vim.notify("Orbit needs the ApogeeNvim launcher. Check your installation.", vim.log.levels.WARN)
      return
    end
    -- Keep this editor and unsaved buffers alive while a second profile is open.
    require("snacks").terminal.open({ manager, "orbit" }, { win = { width = 0.94, height = 0.9 } })
  end
  table.insert(entries, { "O", "po", "Orbit profiles", "Terminal", orbit })
end

---@type LazySpec
return {
  {
    "AstroNvim/astrocore",
    opts = function(_, opts)
      local maps = opts.mappings.n
      for _, entry in ipairs(entries) do
        maps["<Leader>" .. entry[2]] = { entry[5], desc = entry[3] }
      end
      maps["<Leader>pg"] = { function() guides().open "MASON.md" end, desc = "Mason guide" }
    end,
  },
  {
    "folke/snacks.nvim",
    opts = function(_, opts)
      local dashboard = opts.dashboard
      local extra = {}
      for _, entry in ipairs(entries) do
        table.insert(extra, {
          key = entry[1],
          action = "<Leader>" .. entry[2],
          icon = require("astroui").get_icon(entry[4], 0, true),
          desc = entry[3],
        })
      end
      require("astrocore").list_insert_unique(dashboard.preset.keys, extra)
      -- Make room for all the tools in a 24-line terminal.
      for i, section in ipairs(dashboard.sections) do
        if section.section == "header" then dashboard.sections[i] = header end
        if section.section == "keys" then
          section.gap, section.padding = 0, 1
        end
      end
    end,
  },
}
