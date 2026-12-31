-- Wait for normal startup work. Do not trigger a sync, update or second install.
local source = debug.getinfo(1, "S").source:sub(2)
local checkout = vim.fs.dirname(vim.fs.dirname(vim.uv.fs_realpath(source)))
local done = false
local function fail(code, message)
  io.stderr:write("ApogeeNvim provisioning failed. " .. message .. "\n")
  vim.cmd("cquit " .. code)
end

local function profile_matches()
  return vim.env.NVIM_APPNAME == "apogee"
    and vim.uv.fs_realpath(vim.fn.stdpath "config") == checkout
    and vim.fs.basename(vim.fn.stdpath "data") == "apogee"
    and vim.fs.basename(vim.fn.stdpath "state") == "apogee"
end

if not profile_matches() then
  fail(2, "The active profile does not point to this checkout.")
  return
end

local timeout = tonumber(vim.env.APOGEE_TIMEOUT or "600")
if not timeout or timeout < 1 or timeout > 7200 or timeout % 1 ~= 0 then
  fail(2, "APOGEE_TIMEOUT must be a whole number of seconds from 1 to 7200.")
  return
end

vim.api.nvim_create_autocmd("User", {
  pattern = "MasonToolsUpdateCompleted",
  once = true,
  callback = function() done = true end,
})

local function check_plugins()
  local plugins = require("lazy.core.config").plugins
  local check = require("lazy.core.plugin").has_errors
  local failed = {}
  for name, plugin in pairs(plugins) do
    if plugin._.cond ~= false and (not plugin._.installed or check(plugin)) then table.insert(failed, name) end
  end
  if not plugins.AstroNvim then table.insert(failed, "AstroNvim") end
  if #failed > 0 then
    return "Missing or failed plugins: " .. table.concat(failed, ", ") .. ". Inspect the plugin manager."
  end
end

local function tool_names(opts)
  local names = {}
  for _, entry in ipairs(opts.ensure_installed) do
    if type(entry) == "string" then
      names[entry] = true
    elseif not entry.condition or entry.condition() then
      names[entry[1]] = true
    end
  end
  return vim.fn.sort(vim.tbl_keys(names))
end

-- AstroCore starts parser builds asynchronously after its tree-sitter CLI is
-- available. Query-only dependencies such as ecma never produce a parser.so.
local function wait_parsers(deadline, auto_install)
  local core = require "astrocore"
  local selected = vim.tbl_get(core, "config", "treesitter", "ensure_installed")
  if not selected or not next(selected) then return end
  if vim.fn.executable "tree-sitter" ~= 1 then
    if not auto_install then
      print "Tree-sitter CLI unavailable. Parser provisioning paused with Mason."
      return
    end
    return "Tree-sitter CLI unavailable after Mason setup. Check the executable and rerun the installer."
  end

  local ts = require "nvim-treesitter"
  local targets = require("nvim-treesitter.config").norm_languages(vim.deepcopy(selected), { unsupported = true })
  local languages = require "nvim-treesitter.parsers"
  local pending, failed = {}, false
  local left = math.max(1, math.floor((deadline - vim.uv.hrtime()) / 1000000))
  local ready = vim.wait(left, function()
    local parsers = ts.get_installed "parsers"
    local queries = ts.get_installed "queries"
    pending = {}
    for _, name in ipairs(targets) do
      local installed = languages[name].install_info and parsers or queries
      if not vim.tbl_contains(installed, name) then table.insert(pending, name) end
    end
    if #pending == 0 then return true end
    failed = vim.api.nvim_exec2("messages", { output = true }).output:find "%[nvim%-treesitter/[^%]]+%] error:" ~= nil
    return failed
  end, 250)
  if failed or not ready then
    local message = failed and "Parser build failure. Pending: " or "Timed out waiting for parsers: "
    return message .. table.concat(pending, ", ") .. ". Check compiler, connectivity and parser logs."
  end
  print(("Verified %d Tree-sitter languages."):format(#targets))
end

local function provision()
  local deadline = vim.uv.hrtime() + timeout * 1000000000
  local problem = check_plugins()
  if problem then return 3, problem end
  local preview = require("lazy.core.config").plugins["markdown-preview.nvim"]
  if preview then
    local backend = require "apogee.preview"
    if not backend.ready(preview) then
      local ok = pcall(backend.build, preview)
      if not ok or not backend.ready(preview) then return 3, "Markdown preview needs npm. Check the registry." end
    end
  end
  local config = require "apogee.config"
  local count = 0
  if config.auto_install then
    -- Loading Mason normally also loads the installer through AstroNvim's
    -- on_load hook. Wait for receipts, since an install directory can exist
    -- before its files and executable links have been committed.
    local registry = require "mason-registry"
    local opts = require("astrocore").plugin_opts "mason-tool-installer.nvim"
    local wanted = tool_names(opts)
    local packages = vim.fs.joinpath(vim.fn.stdpath "data", "mason", "packages")
    local pending = {}
    local ready = vim.wait(timeout * 1000, function()
      pending = {}
      for _, name in ipairs(wanted) do
        local receipt = vim.fs.joinpath(packages, name, "mason-receipt.json")
        if not registry.is_installed(name) or not vim.uv.fs_stat(receipt) then table.insert(pending, name) end
      end
      return done or #pending == 0
    end, 200)
    if not ready or #pending > 0 then
      local reason = ready and "Mason could not install " or "Timed out waiting for "
      return 4, reason .. table.concat(pending, ", ") .. ". Inspect the Mason log and rerun the installer."
    end
    count = #wanted
  end

  local parser_error = wait_parsers(deadline, config.auto_install)
  if parser_error then return 6, parser_error end

  -- Allow scheduled startup notifications to reach Snacks before declaring success.
  vim.wait(200)
  for _, item in ipairs(require("snacks").notifier.get_history()) do
    if item.level == "error" or item.level == vim.log.levels.ERROR then
      return 5, "An error was reported during startup. Check notifications in the editor."
    end
  end
  local summary = config.auto_install and ("%d Mason tools verified."):format(count) or "Mason provisioning paused."
  print("Active plugins verified. " .. summary)
  return 0
end

-- A -S script runs before VimEnter, which starts the asynchronous installers.
vim.api.nvim_create_autocmd("VimEnter", {
  once = true,
  callback = function()
    vim.defer_fn(function()
      local ok, code, message = pcall(provision)
      if not ok then
        fail(3, "The plugin runtime could not initialize. Check startup messages and connection settings.")
      elseif code ~= 0 then
        fail(code, message)
      else
        vim.cmd "qa!"
      end
    end, 300)
  end,
})
