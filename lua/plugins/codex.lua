if not require("apogee.config").ai or vim.fn.executable "codex" == 0 then return {} end

-- Codex CLI, laid out to mirror lua/plugins/claude.lua: under the shared
-- `<Leader>a` AI menu, `<Leader>ax…` does for Codex what `<Leader>ac…` does for
-- Claude. The terminal itself lives in
-- lua/codex_term.lua (a Snacks split, no extra plugin).
--
-- Not mirrored, because Codex has no editor protocol: the WebSocket server
-- start/stop and the accept/deny diff mappings. `<Leader>axQ` ends the session
-- and `<Leader>axd` asks Codex for its `/diff` instead.

local ai_prefix = "<Leader>a"
local prefix = ai_prefix .. "x"

local function codex() return require "codex_term" end

---@type LazySpec
return {
  "AstroNvim/astrocore",
  dependencies = { "folke/snacks.nvim" },
  ---@param opts AstroCoreOpts
  opts = function(_, opts)
    opts.commands = opts.commands or {}
    local commands = opts.commands
    -- `:Codex [args]` toggles; args (e.g. `resume --last`) apply when it starts.
    commands.Codex = { function(a) codex().toggle(a.fargs) end, nargs = "*", desc = "Toggle Codex" }
    commands.CodexFocus = { function(a) codex().focus(a.fargs) end, nargs = "*", desc = "Focus Codex" }
    commands.CodexOpen = { function(a) codex().open(a.fargs) end, nargs = "*", desc = "Open Codex" }
    commands.CodexClose = { function() codex().close() end, desc = "Close Codex" }
    commands.CodexStop = { function() codex().stop() end, desc = "End the Codex session" }
    commands.CodexStatus = { function() codex().status() end, desc = "Codex status" }
    commands.CodexSelectModel = { function() codex().slash "model" end, desc = "Select Codex model" }
    commands.CodexAdd = {
      function(a) codex().add(a.args, a.range > 0 and a.line1 or nil, a.range > 0 and a.line2 or nil) end,
      nargs = "?",
      range = true,
      complete = "file",
      desc = "Add a file to the Codex prompt",
    }
    commands.CodexSend = {
      function(a) codex().send_selection(a.line1, a.line2) end,
      range = true,
      desc = "Send the selected lines to Codex",
    }
    commands.CodexTreeAdd = { function() codex().tree_add() end, desc = "Add the file under the cursor" }
    commands.CodexSendText = {
      function(a) codex().send_text(a.args, { submit = a.bang }) end,
      nargs = "+",
      bang = true,
      desc = "Type text at the Codex prompt (! submits it)",
    }

    local n, v = opts.mappings.n, opts.mappings.v
    -- Declared here as well as in claude.lua so the AI menu exists whichever loads.
    local ai = { desc = "󰚩 AI" }
    n[ai_prefix], v[ai_prefix] = ai, ai
    local group = { desc = "󰧑 Codex" }
    n[prefix], v[prefix] = group, group

    n[prefix .. "c"] = { function() codex().toggle() end, desc = "Toggle" }
    n[prefix .. "f"] = { function() codex().focus() end, desc = "Focus" }
    n[prefix .. "r"] = { function() codex().toggle { "resume" } end, desc = "Resume a session" }
    n[prefix .. "C"] = { function() codex().toggle { "resume", "--last" } end, desc = "Continue last session" }
    n[prefix .. "m"] = { function() codex().slash "model" end, desc = "Select model" }
    n[prefix .. "b"] = { function() codex().add() end, desc = "Add buffer" }
    -- In neo-tree this adds the node(s) under the cursor / selection; elsewhere a
    -- visual selection goes over as path:start-end.
    n[prefix .. "s"] = { function() codex().tree_add() end, desc = "Add file" }
    v[prefix .. "s"] = {
      function()
        if vim.bo.filetype == "neo-tree" then
          codex().tree_add()
        else
          codex().send_selection()
        end
      end,
      desc = "Send selection",
    }
    n[prefix .. "o"] = { function() codex().open() end, desc = "Open" }
    n[prefix .. "q"] = { function() codex().close() end, desc = "Hide" }
    n[prefix .. "i"] = { function() codex().status() end, desc = "Status" }
    n[prefix .. "Q"] = { function() codex().stop() end, desc = "End session" }
    n[prefix .. "d"] = { function() codex().slash "diff" end, desc = "Show diff" }
  end,
}
