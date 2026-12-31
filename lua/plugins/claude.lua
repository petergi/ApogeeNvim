local function has_ui() return #vim.api.nvim_list_uis() > 0 end

-- AI tools share the `<Leader>a` menu; Claude is `<Leader>ac…`, Codex `<Leader>ax…`
-- (see lua/plugins/codex.lua).
local ai_prefix = "<Leader>a"
local prefix = ai_prefix .. "c"

---@type LazySpec
return {
  "coder/claudecode.nvim",
  -- Guard against headless runs (`nvim --headless`, git tooling): no UI means no
  -- reason to spin up the WebSocket server Claude Code connects to. Use `cond`
  -- here, because with `enabled` a headless `:Lazy sync` uninstalls the plugin.
  cond = function() return require("apogee.config").ai and has_ui() and vim.fn.executable "claude" == 1 end,
  dependencies = { "folke/snacks.nvim" },
  -- `cmd` lets lazy.nvim create command stubs that load the plugin on first use,
  -- so `:ClaudeCode` and friends work on a fresh start. Without it, a keys-only
  -- spec defers loading until a <Leader>a* mapping is pressed and the commands
  -- would not exist yet.
  cmd = {
    "ClaudeCode",
    "ClaudeCodeFocus",
    "ClaudeCodeSelectModel",
    "ClaudeCodeAdd",
    "ClaudeCodeSend",
    "ClaudeCodeTreeAdd",
    "ClaudeCodeSendText",
    "ClaudeCodeStatus",
    "ClaudeCodeStart",
    "ClaudeCodeStop",
    "ClaudeCodeOpen",
    "ClaudeCodeClose",
    "ClaudeCodeDiffAccept",
    "ClaudeCodeDiffDeny",
    "ClaudeCodeCloseAllDiffs",
  },
  keys = {
    { prefix .. "c", "<Cmd>ClaudeCode<CR>", desc = "Toggle" },
    { prefix .. "f", "<Cmd>ClaudeCodeFocus<CR>", desc = "Focus" },
    { prefix .. "r", "<Cmd>ClaudeCode --resume<CR>", desc = "Resume a session" },
    { prefix .. "C", "<Cmd>ClaudeCode --continue<CR>", desc = "Continue last session" },
    { prefix .. "m", "<Cmd>ClaudeCodeSelectModel<CR>", desc = "Select model" },
    { prefix .. "b", "<Cmd>ClaudeCodeAdd %<CR>", desc = "Add buffer" },
    { prefix .. "s", "<Cmd>ClaudeCodeSend<CR>", mode = "v", desc = "Send selection" },
    {
      prefix .. "s",
      "<Cmd>ClaudeCodeTreeAdd<CR>",
      -- Visual mode too: the plugin resolves a multi-line selection in a tree
      -- buffer into one @mention per file, so V-selecting a block adds them all.
      mode = { "n", "v" },
      desc = "Add file",
      ft = { "NvimTree", "neo-tree", "oil", "minifiles", "netrw", "snacks_picker_list" },
    },
    -- Terminal/server lifecycle. `ClaudeCode` toggles, but explicit open/close is
    -- handy when a diff has stolen the layout and toggling would guess wrong.
    { prefix .. "o", "<Cmd>ClaudeCodeOpen<CR>", desc = "Open" },
    { prefix .. "q", "<Cmd>ClaudeCodeClose<CR>", desc = "Hide" },
    { prefix .. "i", "<Cmd>ClaudeCodeStatus<CR>", desc = "Status" },
    { prefix .. "S", "<Cmd>ClaudeCodeStart<CR>", desc = "Start server" },
    { prefix .. "Q", "<Cmd>ClaudeCodeStop<CR>", desc = "Stop server" },
    -- Diff management
    { prefix .. "a", "<Cmd>ClaudeCodeDiffAccept<CR>", desc = "Accept diff" },
    { prefix .. "d", "<Cmd>ClaudeCodeDiffDeny<CR>", desc = "Deny diff" },
    { prefix .. "x", "<Cmd>ClaudeCodeCloseAllDiffs<CR>", desc = "Close all diffs" },
  },
  opts = {
    -- Jump into the terminal right after a send so the selection can be followed
    -- by a prompt without a second keystroke.
    focus_after_send = true,
    terminal = {
      provider = "snacks",
      split_width_percentage = 0.35,
      -- Spawn Claude at the repository root rather than wherever the rooter has
      -- parked `:pwd`, so its file lookups and shell commands see the whole repo.
      git_repo_cwd = true,
    },
  },
  specs = {
    {
      "AstroNvim/astrocore",
      opts = function(_, opts)
        local ai = { desc = "󰚩 AI" }
        opts.mappings.n[ai_prefix], opts.mappings.v[ai_prefix] = ai, ai
        local group = { desc = "󱚦 Claude Code" }
        opts.mappings.n[prefix] = group
        -- Without the visual-mode entry, which-key shows a bare `<Leader>a` when
        -- reaching for the send-selection mapping.
        opts.mappings.v[prefix] = group
      end,
    },
  },
}
