-- Codex CLI in a Snacks terminal split, shaped to match the claudecode.nvim setup
-- in lua/plugins/claude.lua: same side, same width, same repo-root cwd, and the
-- same toggle/focus/send verbs.
--
-- Codex has no editor protocol like Claude's WebSocket one, so "adding" a file or
-- a selection means pasting its path (with a line range) into the prompt, and
-- there are no in-editor diffs to accept or deny: approvals happen in the TUI.

local M = {}

M.config = {
  cmd = "codex",
  split_side = "right",
  split_width_percentage = 0.35,
  focus_after_send = true,
  -- A fresh Codex needs a moment before its prompt accepts input.
  startup_delay_ms = 1500,
}

---@type snacks.win?
local term
---@type string?
local term_cwd

local function running() return term ~= nil and term:buf_valid() end

local function repo_root() return vim.fs.root(0, ".git") or vim.fn.getcwd() end

---@param args? string[] extra CLI arguments, only used when Codex is not running yet
---@return boolean started whether a new process was spawned
local function ensure(args)
  if running() then return false end
  if vim.fn.executable(M.config.cmd) == 0 then
    vim.notify("`" .. M.config.cmd .. "` not found in PATH", vim.log.levels.ERROR, { title = "Codex" })
    return false
  end
  local cmd = { M.config.cmd }
  vim.list_extend(cmd, args or {})
  term_cwd = repo_root()
  term = require("snacks").terminal.open(cmd, {
    cwd = term_cwd,
    win = {
      position = M.config.split_side,
      width = M.config.split_width_percentage,
      height = 0,
      relative = "editor",
      bo = { filetype = "codex" },
      keys = {
        codex_new_line = {
          "<S-CR>",
          -- Ctrl-J is Codex's "insert newline".
          function(self) vim.fn.chansend(vim.bo[self.buf].channel, "\n") end,
          mode = "t",
          desc = "New line",
        },
      },
    },
  })
  term:on("BufWipeout", function() term = nil end, { buf = true })
  return true
end

function M.is_running() return running() end

---Open (or re-show) and focus the Codex terminal.
---@param args? string[]
function M.open(args)
  if not ensure(args) and running() then
    term:show()
    term:focus()
    vim.cmd.startinsert()
  end
end

M.focus = M.open

function M.close()
  if running() then term:hide() end
end

---Toggle the split. `args` only apply when this starts a new Codex.
---@param args? string[]
function M.toggle(args)
  if running() and term:win_valid() then
    term:hide()
  else
    M.open(args)
  end
end

---End the Codex session and remove its terminal.
function M.stop()
  if not running() then return end
  local t = term
  term = nil
  t:close { buf = true }
end

---Insert text at the Codex prompt (as a paste, so it is not interpreted as
---keystrokes), starting Codex first if needed.
---@param text string
---@param opts? { submit?: boolean }
function M.send_text(text, opts)
  opts = opts or {}
  local started = ensure()
  if not running() then return end
  local function send()
    if not running() then return end
    local chan = vim.bo[term.buf].channel
    vim.fn.chansend(chan, "\27[200~" .. text .. "\27[201~")
    if opts.submit then vim.defer_fn(function() pcall(vim.fn.chansend, chan, "\r") end, 50) end
  end
  if started then
    vim.defer_fn(send, M.config.startup_delay_ms)
  else
    send()
  end
  if M.config.focus_after_send then
    M.open()
  elseif not term:win_valid() then
    term:show()
  end
end

---Path as Codex should see it: relative to its cwd when inside it.
---@param path string
local function rel(path)
  path = vim.fs.normalize(vim.fn.fnamemodify(path, ":p"))
  local base = vim.fs.normalize(term_cwd or repo_root())
  if path:sub(1, #base + 1) == base .. "/" then return path:sub(#base + 2) end
  return path
end

---@param paths string[]
local function send_paths(paths)
  if #paths == 0 then return end
  -- Resolve the cwd before formatting so relative paths match a fresh session.
  if not running() then term_cwd = repo_root() end
  local parts = vim.tbl_map(rel, paths)
  M.send_text(table.concat(parts, " ") .. " ")
end

---Reference a file, optionally with a line range.
---@param path? string defaults to the current buffer
---@param line1? integer
---@param line2? integer
function M.add(path, line1, line2)
  path = (path and path ~= "") and vim.fn.expand(path) or vim.api.nvim_buf_get_name(0)
  if path == "" then
    vim.notify("Buffer has no file", vim.log.levels.WARN, { title = "Codex" })
    return
  end
  if not running() then term_cwd = repo_root() end
  local ref = rel(path)
  if line1 then ref = ref .. ":" .. line1 .. (line2 and line2 ~= line1 and ("-" .. line2) or "") end
  M.send_text(ref .. " ")
end

---Reference the visual selection (or an explicit line range) as path:start-end.
---@param line1? integer
---@param line2? integer
function M.send_selection(line1, line2)
  if not line1 then
    line1, line2 = vim.fn.line "v", vim.fn.line "."
    if line1 > line2 then
      line1, line2 = line2, line1
    end
    vim.api.nvim_feedkeys(vim.keycode "<Esc>", "nx", false)
  end
  M.add(nil, line1, line2)
end

---Add the neo-tree node(s) under the cursor / visual selection.
function M.tree_add()
  if vim.bo.filetype ~= "neo-tree" then return M.add() end
  local state = require("neo-tree.sources.manager").get_state(vim.b.neo_tree_source or "filesystem")
  local first, last = vim.fn.line "v", vim.fn.line "."
  if not vim.fn.mode():match "^[vV\22]" then first = last end
  if first > last then
    first, last = last, first
  end
  local paths = {}
  for lnum = first, last do
    local node = state.tree and state.tree:get_node(lnum)
    local path = node and (node.path or node:get_id())
    if path then paths[#paths + 1] = path end
  end
  if first ~= last then vim.api.nvim_feedkeys(vim.keycode "<Esc>", "nx", false) end
  send_paths(paths)
end

---Run a Codex slash command such as `/model` or `/diff`.
---@param name string
function M.slash(name) M.send_text("/" .. name, { submit = true }) end

function M.status()
  local msg = "not running"
  if running() then
    local pid = vim.fn.jobpid(vim.bo[term.buf].channel)
    msg = ("running (pid %d, %s)\ncwd: %s"):format(pid, term:win_valid() and "visible" or "hidden", term_cwd)
  end
  vim.notify(msg, vim.log.levels.INFO, { title = "Codex" })
end

return M
