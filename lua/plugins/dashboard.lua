-- ApogeeNvim's start screen and discovery menus share the same actions.
local function guides() return require "apogee.guides" end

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
      dashboard.preset.header = [[
      .                 *           .
       ___   ___  ___   ___ ___ ___
      / _ | / _ \/ _ \ / __/ __/ __/
     / __ |/ ___/ // // (_ / _// _/
    /_/ |_/_/   \___/ \___/___/___/
           N V I M   ·   AstroNvim]]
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
      for _, section in ipairs(dashboard.sections) do
        if section.section == "header" then section.padding = 1 end
        if section.section == "keys" then
          section.gap, section.padding = 0, 1
        end
      end
    end,
  },
}
