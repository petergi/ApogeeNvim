-- The community build calls an autoload function before a fresh plugin is
-- on the runtime path. Use its Node fallback, which also runs on Linux ARM.
local M = {}

function M.build(plugin)
  local app = vim.fs.joinpath(plugin.dir, "app")
  -- Use a frozen npm graph when the upstream checkout supplies one.
  local locked = vim.uv.fs_stat(vim.fs.joinpath(app, "package-lock.json"))
    or vim.uv.fs_stat(vim.fs.joinpath(app, "npm-shrinkwrap.json"))
  local cmd = { "npm", locked and "ci" or "install", "--ignore-scripts", "--no-audit", "--no-fund" }
  if not locked then table.insert(cmd, "--no-package-lock") end
  local result = vim.system(cmd, { cwd = app }):wait(90000)
  if result.code ~= 0 then error "Markdown preview needs npm and access to the npm registry." end
end

-- An older build can have an installed checkout with no working backend.
function M.ready(plugin)
  local modules = vim.fs.joinpath(plugin.dir, "app", "node_modules")
  for _, name in ipairs { "@chemzqm/neovim", "log4js", "socket.io", "tslib" } do
    if not vim.uv.fs_stat(vim.fs.joinpath(modules, name, "package.json")) then return false end
  end
  return true
end

return M
