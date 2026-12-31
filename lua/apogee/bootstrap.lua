-- Bootstrap the manager before lazy.nvim can enforce the rest of the lock.
local M = {}

function M.install(target)
  local lockfile = vim.fs.joinpath(vim.fn.stdpath "config", "lazy-lock.json")
  local lock = vim.json.decode(table.concat(vim.fn.readfile(lockfile), "\n"))
  local pin = lock["lazy.nvim"] and lock["lazy.nvim"].commit
  assert(type(pin) == "string" and #pin == 40 and pin:match "^[0-9a-f]+$", "Invalid lazy.nvim pin")

  local env = vim.fn.environ()
  for key in pairs(env) do
    if key:match "^GIT_" then env[key] = nil end
  end
  env.GIT_ALLOW_PROTOCOL = "https"
  env.GIT_TERMINAL_PROMPT = "0"
  local function git(...)
    local result = vim
      .system({ "git", "-c", "core.hooksPath=/dev/null", ... }, {
        env = env,
        clear_env = true,
        text = true,
        stdin = false,
      })
      :wait(120000)
    assert(result.code == 0, "Git failed. Check network access and the distribution lockfile.")
    return vim.trim(result.stdout or "")
  end

  local parent = vim.fs.dirname(target)
  vim.fn.mkdir(parent, "p", 448)
  local stage = assert(vim.uv.fs_mkdtemp(parent .. "/.lazy-XXXXXX"))
  local ok, err = pcall(function()
    git("clone", "--filter=blob:none", "--no-checkout", "https://github.com/folke/lazy.nvim.git", stage)
    git("-C", stage, "checkout", "--detach", pin)
    assert(git("-C", stage, "rev-parse", "HEAD") == pin, "Unexpected lazy.nvim revision")
    assert(not vim.uv.fs_lstat(target), "A plugin manager already exists at the destination")
    assert(vim.uv.fs_rename(stage, target))
  end)
  if not ok then
    vim.fn.delete(stage, "rf")
    error(err)
  end
end

return M
