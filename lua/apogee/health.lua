local M = {}

function M.check()
  local h = vim.health
  h.start "ApogeeNvim profile"
  h.info("Configuration  " .. vim.fn.stdpath "config")
  h.info("Data  " .. vim.fn.stdpath "data")
  if vim.env.NVIM_APPNAME == "apogee" then
    h.ok "Isolated apogee profile"
  elseif vim.env.NVIM_APPNAME and vim.env.NVIM_APPNAME == vim.env.APOGEE_ORBIT_PROFILE then
    h.ok("Isolated Orbit profile  " .. vim.env.NVIM_APPNAME)
  else
    h.error "Unexpected profile"
  end
  local missing = {}
  for name, plugin in pairs(require("lazy.core.config").plugins) do
    if not plugin._.installed then table.insert(missing, name) end
  end
  if #missing == 0 then
    h.ok "All active plugins installed"
  else
    h.warn("Missing  " .. table.concat(missing, ", "))
  end

  h.start "Project tools"
  local registry = require "mason-registry"
  local installed = registry.get_installed_package_names()
  local required = require("astrocore").plugin_opts("mason-tool-installer.nvim").ensure_installed
  local pending = {}
  for _, pkg in ipairs(required) do
    if not vim.tbl_contains(installed, pkg) then table.insert(pending, pkg) end
  end
  h.info(("%d Mason packages installed. Space p t opens the tool guide."):format(#installed))
  if #pending > 0 then h.warn("Pending or missing  " .. table.concat(pending, ", ")) end
  for _, cmd in ipairs { "git", "rg", "node", "python3", "go", "cargo", "rustc", "dotnet", "netcoredbg" } do
    local exe = vim.fn.exepath(cmd)
    if exe == "" then
      h.warn(cmd .. " unavailable. Check the relevant installation or language guide with Space p d.")
    else
      h.ok(cmd .. "  " .. exe)
    end
  end
end

return M
