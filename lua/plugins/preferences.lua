local config = require "apogee.config"

---@type LazySpec
return {
  { "AstroNvim/astroui", opts = { colorscheme = config.colorscheme } },
  {
    "WhoIsSethDaniel/mason-tool-installer.nvim",
    optional = true,
    opts = function(_, opts)
      if not config.auto_install then opts.run_on_start = false end
      -- The Python pack imports two extra type checkers. Only BasedPyright is active.
      opts.ensure_installed = vim.tbl_filter(
        function(name) return name ~= "pyrefly" and name ~= "ty" end,
        opts.ensure_installed
      )
      if config.pack "rust" then require("astrocore").list_insert_unique(opts.ensure_installed, { "rust-analyzer" }) end
    end,
  },
}
