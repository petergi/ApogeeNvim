-- Run after first launch with this checkout installed and default preferences.
local function check()
  assert(vim.env.NVIM_APPNAME == "apogee", "Incorrect profile")
  local root = vim.uv.fs_realpath(vim.fn.stdpath "config")
  assert(root == vim.uv.cwd(), "Run from the installed ApogeeNvim checkout")
  for _, area in ipairs { "data", "state", "cache" } do
    assert(vim.fs.basename(vim.fn.stdpath(area)) == "apogee", area)
  end
  vim.wait(1500)
  for _, n in ipairs(require("snacks").notifier.get_history()) do
    assert(n.level ~= "error", n.msg)
  end
  if require("apogee.config").orbit then assert(vim.fn.maparg(" po", "n", false, true).desc) end
  for _, key in ipairs { "pt", "pe", "pk", "pd", "pl", "ph", "pg", "pm", "ps" } do
    assert(vim.fn.maparg(" " .. key, "n", false, true).desc, key)
  end
  local function open(fn)
    fn()
    local picker = assert(require("snacks").picker.get()[1], "Picker did not open")
    assert(vim.wait(1500, function() return picker:count() > 0 end))
    local items = picker:items()
    picker:close()
    vim.wait(100)
    return items
  end
  local guides = require "apogee.guides"
  local entries = open(guides.plugins)
  for _, entry in ipairs(entries) do
    assert(entry.status ~= "Missing" and entry.status ~= "Unlisted", entry.name)
    assert(entry.key ~= "" and vim.fn.readfile(entry.file)[entry.pos[1]]:find("[" .. entry.name .. "]", 1, true))
  end
  assert(#open(function() guides.documents(true) end) == 4)
  local tools = open(guides.tools)
  local catalog = table.concat(vim.fn.readfile(root .. "/docs/MASON.md"), "\n")
  local required = require("astrocore").plugin_opts("mason-tool-installer.nvim").ensure_installed
  if require("apogee.config").pack "toml" then
    assert(vim.tbl_contains(required, "tombi"), "Missing Tombi request")
    assert(not vim.tbl_contains(required, "taplo"), "Duplicate TOML server request")
  end
  for _, tool in ipairs(required) do
    assert(catalog:find("`" .. tool .. "`", 1, true), "Tool missing from the guide: " .. tool)
  end
  if vim.tbl_contains(required, "cronstrue") then
    local package = vim.fn.exepath "cronstrue"
    assert(package:find(vim.fn.stdpath "data" .. "/mason/", 1, true), "Wait for Mason to finish provisioning")
    local out = vim.fn.system { package, "*/15 * * * *" }
    assert(vim.v.shell_error == 0 and out:find "Every 15 minutes", "Cron example failed")
  end

  local plugins = require("lazy.core.config").plugins
  if plugins["venv-selector.nvim"] then
    assert(vim.fn.maparg(" lv", "n", false, true).desc == "Select VirtualEnv", "Missing environment picker")
    assert(vim.fn.exists ":VenvSelect" == 2, "Missing VenvSelect command")
  end
  if plugins["nvim-lsp-file-operations"] then
    local ops = vim.lsp.config["*"].capabilities.workspace.fileOperations
    for _, event in ipairs { "willRename", "didRename", "willCreate", "didCreate", "willDelete", "didDelete" } do
      assert(ops[event], "Missing file operation: " .. event)
    end
  end

  local dashboard = require("snacks").dashboard()
  local apogee = vim.trim(vim.fn.readfile(root .. "/VERSION")[1])
  local nvim = "Nvim v" .. tostring(vim.version())
  local astro = "AstroNvim " .. require("astronvim").version()
  local width = vim.api.nvim_win_get_width(dashboard.win)
  for _, columns in ipairs { 60, 40, 32, width } do
    vim.api.nvim_win_set_width(dashboard.win, columns)
    dashboard:update()
    local lines = vim.api.nvim_buf_get_lines(dashboard.buf, 0, -1, false)
    local screen = table.concat(lines, "\n")
    assert(screen:find("v" .. apogee, 1, true), "Missing ApogeeNvim version")
    assert(screen:find(nvim, 1, true) and screen:find(astro, 1, true), "Missing editor versions")
    assert(screen:find "Plugin explorer +p", "Missing dashboard shortcut")
    assert(screen:find "plugins" and screen:find "ms", "Missing startup time")
    local visible = columns - vim.fn.getwininfo(dashboard.win)[1].textoff
    for _, line in ipairs(lines) do
      assert(vim.api.nvim_strwidth(line) <= visible, "Clipped dashboard row at " .. columns .. " columns: " .. line)
    end
  end
  print(("Verified %d plugin entries, %d installed tools and four language guides"):format(#entries, #tools))
end

local ok, err = xpcall(check, debug.traceback)
if not ok then
  print(err)
  vim.cmd "cquit"
end
vim.cmd "qa!"
