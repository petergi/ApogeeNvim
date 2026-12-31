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
local function header(view)
  -- Snacks resolves this section on every resize. Leave room for the fold
  -- column on the left and keep the shortcut column inside the window.
  local width = math.max(1, vim.api.nvim_win_get_width(view.win) - 2)
  view.opts.width = math.min(60, width)
  local file = vim.fs.joinpath(vim.fn.stdpath "config", "VERSION")
  local ok, lines = pcall(vim.fn.readfile, file, "", 1)
  local version = ok and vim.trim(lines[1] or "") or ""
  local apogee = version ~= "" and "v" .. version or "unknown"
  local astro = require("astronvim").version() or "unknown"

  local text
  if width >= #logo[1] + 2 * #apogee then
    -- Snacks centers each row independently. Balance the version on the
    -- middle row with a left inset so the strokes of the logo stay aligned.
    local rows = vim.tbl_map(function(line) return line .. (" "):rep(#logo[1] - #line) end, logo)
    rows[3] = (" "):rep(#apogee) .. rows[3]
    text = {
      { table.concat(rows, "\n", 1, 3), hl = "header" },
      { apogee, hl = "Comment" },
      { "\n" .. table.concat(rows, "\n", 4), hl = "header" },
    }
  else
    text = { { "ApogeeNvim ", hl = "header" }, { apogee, hl = "Comment" } }
  end
  local nvim = "v" .. tostring(vim.version())
  local separator = #nvim + #astro + 20 <= width and "  ·  " or "\n"
  vim.list_extend(text, {
    { "\nNvim ", hl = "header" },
    { nvim, hl = "Comment" },
    { separator .. "AstroNvim ", hl = "header" },
    { astro, hl = "Comment" },
  })
  return { align = "center", padding = 1, text = text }
end

local function startup(view)
  if view.opts.width >= 44 then return { section = "startup" } end
  local stats = require("lazy").stats()
  local text = ("%d/%d plugins · %.0fms"):format(stats.loaded, stats.count, stats.startuptime)
  return { align = "center", text = { { text, hl = "footer" } } }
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
        if section.section == "startup" then dashboard.sections[i] = startup end
        if section.section == "keys" then
          section.gap, section.padding = 0, 1
        end
      end
    end,
  },
}
