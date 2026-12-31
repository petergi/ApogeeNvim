-- The Markdown guides are also the source of the searchable menus.
local M = {}
local docs = vim.fs.joinpath(vim.fn.stdpath "config", "docs")

local function path(file) return vim.fs.joinpath(docs, file) end

local function plain(text) return (text:gsub("`", ""):gsub("%*%*", "")) end

local function display(title, items)
  if #items == 0 then return vim.notify("No entries for " .. title) end
  local picker = require("snacks").picker
  picker.pick {
    title = title .. "   ·   Enter opens the guide   ·   Esc closes",
    items = items,
    matcher = { fuzzy = false },
    layout = { preset = "vertical", layout = { width = 0.94, max_width = 118 } },
    preview = "preview",
    win = {
      input = { keys = { ["<Esc>"] = { "cancel", mode = { "n", "i" } } } },
      preview = { minimal = true, wo = { wrap = true, linebreak = true } },
    },
    format = function(item)
      return {
        { picker.util.align(item.name, 28, { truncate = true }) .. "  ", "Title" },
        { picker.util.align(item.status, 11, { truncate = true }) .. " ", "Type" },
        { picker.util.align(item.key, 27, { truncate = true }) .. " ", "Special" },
        -- Narrow terminals already show the full group in the preview.
        { vim.o.columns >= 100 and item.group or "", "Comment" },
      }
    end,
  }
end

local function item(file, line, name, status, key, group, detail)
  return {
    file = path(file),
    pos = { line, 0 },
    name = name,
    status = status,
    key = key,
    group = group,
    text = table.concat({ name, group, status, key, detail }, " "),
    preview = { text = name .. "   ·   " .. group .. "   ·   " .. status .. "\n" .. key .. "\n\n" .. detail },
  }
end

function M.tools()
  local registry = require "mason-registry"
  local rows, group = {}, ""
  for line, text in ipairs(vim.fn.readfile(path "MASON.md")) do
    group = text:match "^### (.+)" or group
    local name, mode, key, detail = text:match "^|%s*`([%w_.-]+)`%s*|%s*([^|]-)%s*|%s*([^|]-)%s*|%s*(.-)%s*|%s*$"
    if name then rows[name] = { line, mode, plain(key), group, plain(detail) } end
  end

  local items = {}
  for _, name in ipairs(vim.fn.sort(registry.get_installed_package_names())) do
    local ok, pkg = pcall(registry.get_package, name)
    local bins = ok and table.concat(vim.fn.sort(vim.tbl_keys(pkg.spec.bin or {})), ", ") or ""
    local row = rows[name]
      or { 1, "Unlisted", "Space p m", "Other", "Press Enter on this package in Mason for details." }
    local detail = row[5] .. "\n\nExecutables   " .. (bins ~= "" and bins or "See Mason")
    table.insert(items, item("MASON.md", row[1], name, row[2], row[3], row[4], detail))
  end
  display("Mason tools", items)
end

function M.plugins()
  local configured = require("lazy.core.config").plugins
  local items, seen, group = {}, {}, ""
  local lines = vim.fn.readfile(path "PLUGINS.md")
  for line, text in ipairs(lines) do
    group = text:match "^## (.+)" or group
    local name = text:match "^### %[(.-)%]"
    if name then
      local plugin = configured[name]
      local status = "Inactive"
      if plugin then status = plugin._.loaded and "Loaded" or (plugin._.installed and "Available" or "Missing") end
      local key, detail = "", {}
      for index = line + 1, #lines do
        local content = lines[index]
        if content:match "^##" then break end
        local action = content:match "^%*%*Try%*%* (.+)"
        if action then
          key = plain(action)
        elseif content ~= "" then
          table.insert(detail, plain(content:gsub("%[([^%]]+)%]%([^)]+%)", "%1")))
        end
      end
      table.insert(items, item("PLUGINS.md", line, name, status, key, group, table.concat(detail, "\n\n")))
      seen[name] = true
    end
  end
  for name in pairs(configured) do
    if not seen[name] then
      table.insert(
        items,
        item("PLUGINS.md", 1, name, "Unlisted", "Space p s", "Other", "Inspect this plugin in lazy.nvim.")
      )
    end
  end
  display("Plugin explorer", items)
end

function M.documents(languages)
  local items = {}
  for _, file in ipairs(vim.fn.globpath(docs, languages and "languages/*.md" or "**/*.md", false, true)) do
    local relative = vim.fs.relpath(docs, file)
    local lines = vim.fn.readfile(file)
    local name = lines[1]:gsub("^# ", "")
    local sections = {}
    for _, line in ipairs(lines) do
      local heading = line:match "^## (.*)"
      if heading then table.insert(sections, plain(heading)) end
    end
    local group = relative:find "/" and "Language" or "Guide"
    table.insert(items, item(relative, 1, name, group, relative, "", table.concat(sections, "\n")))
  end
  display(languages and "Language guides" or "Documentation", items)
end

function M.open(file) vim.cmd("edit +1 " .. vim.fn.fnameescape(path(file))) end

function M.bindings()
  -- The stock picker executes a selected mapping, which can change files or update tools.
  require("snacks").picker.keymaps {
    title = "Keybindings   ·   Enter opens the reference",
    win = { input = { keys = { ["<Esc>"] = { "cancel", mode = { "n", "i" } } } } },
    confirm = function(picker)
      picker:close()
      vim.schedule(function() M.open "KEYMAPS.md" end)
    end,
  }
end

return M
