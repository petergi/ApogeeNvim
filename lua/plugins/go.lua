if not require("apogee.config").pack "go" then return {} end

-- ApogeeNvim additions on top of `astrocommunity.pack.go` (imported in `community.lua`),
-- which already provides gopls, the Go tools, DAP, gopher.nvim and neotest-golang.

-- Jump from a stack trace line such as `pkg/server/main.go:42` to that file and line.
local function preview_stack_trace()
  local filepath, line_nr = vim.api.nvim_get_current_line():match "([^%s]+/[^%s]+%.go):(%d+)"
  if not filepath then return end
  vim.cmd.wincmd "k"
  vim.cmd.edit(vim.fn.fnameescape(filepath))
  pcall(vim.api.nvim_win_set_cursor, 0, { tonumber(line_nr), 0 })
end

---@type LazySpec
return {
  {
    "AstroNvim/astrocore",
    ---@type AstroCoreOpts
    opts = {
      filetypes = { extension = { api = "goctl" } },
      autocmds = {
        go_stack_trace_jump = {
          {
            event = "FileType",
            pattern = "dap-repl",
            desc = "Map gd to jump to the Go stack trace line under the cursor",
            callback = function(args)
              vim.keymap.set("n", "gd", preview_stack_trace, { buffer = args.buf, desc = "Jump to error line" })
            end,
          },
        },
      },
    },
  },
  {
    "AstroNvim/astrolsp",
    ---@type AstroLSPOpts
    opts = {
      ---@diagnostic disable: missing-fields
      config = {
        gopls = {
          -- gopls does not advertise semantic tokens without dynamic registration:
          -- https://github.com/golang/go/issues/60903
          on_attach = function(client)
            if client.server_capabilities.semanticTokensProvider then return end
            local semantic = vim.tbl_get(client.config, "capabilities", "textDocument", "semanticTokens")
            if not semantic then return end
            client.server_capabilities.semanticTokensProvider = {
              full = true,
              legend = { tokenTypes = semantic.tokenTypes, tokenModifiers = semantic.tokenModifiers },
              range = true,
            }
          end,
          -- The community pack still sets a few names that gopls v0.25 no longer has.
          before_init = function(_, config)
            local gopls = vim.tbl_get(config, "settings", "gopls")
            if not gopls then return end
            gopls.completeUnimported = nil
            if gopls.analyses then
              gopls.analyses.undeclaredname = nil
              gopls.analyses.useany = nil
            end
          end,
          -- Only the settings that differ from the community pack.
          settings = {
            gopls = {
              analyses = { ST1003 = false, SA5008 = false },
              usePlaceholders = false,
            },
          },
        },
      },
    },
  },
  -- go-zero `.api` files; only active when the `goctl` CLI is installed.
  {
    "chaozwn/goctl.nvim",
    ft = "goctl",
    cond = vim.fn.executable "goctl" == 1,
    opts = {},
    init = function()
      vim.api.nvim_create_autocmd("FileType", {
        group = vim.api.nvim_create_augroup("GoctlAutocmd", { clear = true }),
        pattern = "goctl",
        callback = function(args)
          vim.keymap.set("n", "<Leader>lf", "<Cmd>GoctlApiFormat<CR>", { buffer = args.buf, desc = "Format Buffer" })
        end,
      })
    end,
  },
}
