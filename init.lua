-- Entry point: installs the plugin manager (lazy.nvim) if it is missing, then
-- loads lua/lazy_setup.lua. It rarely needs changing. Settings and plugins go in
-- lua/plugins/. See README.md for an overview.

-- Orbit may launch an explicitly cloned checkout with its own app name.
local app = vim.env.NVIM_APPNAME
local clone = app
  and vim.env.APOGEE_ORBIT_PROFILE == app
  and app:lower() ~= "nvim"
  and #app <= 64
  and app:match "^[a-zA-Z0-9][a-zA-Z0-9._-]*$"
if app ~= "apogee" and not clone then
  vim.api.nvim_err_writeln "ApogeeNvim needs its own profile. Start it with NVIM_APPNAME=apogee nvim."
  return
end

local lazypath = vim.fn.stdpath "data" .. "/lazy/lazy.nvim"

if not vim.uv.fs_lstat(lazypath) then
  local ok, err = pcall(function() require("apogee.bootstrap").install(lazypath) end)
  if not ok then
    vim.api.nvim_err_writeln("Cannot install the pinned lazy.nvim revision. " .. tostring(err))
    vim.cmd "cquit 1"
    return
  end
end

vim.opt.rtp:prepend(lazypath)

-- Stop with a clear message if lazy.nvim could not be loaded.
if not pcall(require, "lazy") then
  -- stylua: ignore
  vim.api.nvim_echo({ { ("Unable to load lazy from: %s\n"):format(lazypath), "ErrorMsg" }, { "Press any key to exit...", "MoreMsg" } }, true, {})
  if #vim.api.nvim_list_uis() > 0 then vim.fn.getchar() end
  vim.cmd "cquit 1"
end

require "lazy_setup"
