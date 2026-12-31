if not require("apogee.config").pack "toml" then return {} end

-- The community pack still requests Taplo, which nvim-lspconfig deprecated.
-- Replace that request in both installers without touching tools already on disk.
local function use_tombi(_, opts)
  local tools = vim.tbl_filter(function(name) return name ~= "taplo" end, opts.ensure_installed or {})
  opts.ensure_installed = require("astrocore").list_insert_unique(tools, { "tombi" })
end

local function hover()
  local crates_ok, crates = pcall(require, "crates")
  if crates_ok and vim.fn.expand "%:t" == "Cargo.toml" and crates.popup_available() then
    crates.show_popup()
  else
    vim.lsp.buf.hover()
  end
end

---@type LazySpec
return {
  { "mason-org/mason-lspconfig.nvim", optional = true, opts = use_tombi },
  { "WhoIsSethDaniel/mason-tool-installer.nvim", optional = true, opts = use_tombi },
  {
    "AstroNvim/astrolsp",
    opts = {
      handlers = { taplo = false },
      config = {
        tombi = {
          on_attach = function(_, bufnr)
            require("astrocore").set_mappings({
              n = { K = { hover, desc = "Show Crate Documentation" } },
            }, { buffer = bufnr })
          end,
        },
      },
    },
  },
}
