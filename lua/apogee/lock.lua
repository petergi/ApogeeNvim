-- lazy.nvim rewrites its lock on missing-plugin installs. A partial selection
-- can drop unrelated pins, so keep one working copy per checkout and pack set.
local M = {}
local uv = vim.uv

local function directory(parent, name)
  local path = vim.fs.joinpath(parent, name)
  if not uv.fs_lstat(path) then uv.fs_mkdir(path, 448) end -- owner-only (0700)
  local kind = uv.fs_lstat(path)
  assert(kind and kind.type == "directory", "ApogeeNvim needs a real directory at " .. path)
  return path
end

function M.path()
  local checkout = assert(uv.fs_realpath(vim.fn.stdpath "config"))
  local source = vim.fs.joinpath(checkout, "lazy-lock.json")
  local selection = require("apogee.config").selection()
  local fingerprint =
    vim.fn.sha256(checkout .. "\n" .. selection .. "\n" .. table.concat(vim.fn.readfile(source), "\n"))
  local state = vim.fn.stdpath "state"
  vim.fn.mkdir(state, "p", 448)
  local base = assert(uv.fs_realpath(state))
  assert(not vim.fs.relpath(checkout, base), "ApogeeNvim state must be outside the checkout")
  local locks = directory(directory(base, "manager"), "locks")
  local path = vim.fs.joinpath(locks, fingerprint .. ".json")
  if not uv.fs_lstat(path) then
    local ok, err, code = uv.fs_copyfile(source, path, { excl = true })
    assert(ok or code == "EEXIST", err)
  end
  local stat = uv.fs_lstat(path)
  assert(stat and stat.type == "file" and stat.nlink == 1, "Refusing a linked plugin lockfile")
  return path
end

return M
