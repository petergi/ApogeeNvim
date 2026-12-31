if not require("apogee.config").pack "python" then return {} end

-- Importing `astrocommunity.pack.python` also pulls in its optional `pyrefly`, `ty` and
-- `ruff` variants, so three type checkers attach to every Python file. Keep basedpyright
-- for types and ruff for linting; black and isort (from the pack) do the formatting.

---@type LazySpec
return {
  "AstroNvim/astrolsp",
  ---@param opts AstroLSPOpts
  opts = function(_, opts)
    opts.handlers.pyrefly, opts.handlers.ty = false, false
    opts.formatting.disabled = require("astrocore").list_insert_unique(opts.formatting.disabled, { "ruff" })
  end,
}
