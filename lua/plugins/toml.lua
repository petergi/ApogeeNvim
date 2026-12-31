if not require("apogee.config").pack "toml" then return {} end

-- ApogeeNvim additions on top of `astrocommunity.pack.toml` (imported in `community.lua`).

---@type LazySpec
return {
  "AstroNvim/astrolsp",
  ---@type AstroLSPOpts
  opts = {
    ---@diagnostic disable: missing-fields
    config = {
      taplo = {
        on_attach = function(_, bufnr)
          require("astrocore").set_mappings({
            n = {
              K = {
                function()
                  local crates_ok, crates = pcall(require, "crates")
                  if crates_ok and vim.fn.expand "%:t" == "Cargo.toml" and crates.popup_available() then
                    crates.show_popup()
                  else
                    vim.lsp.buf.hover()
                  end
                end,
                desc = "Show Crate Documentation",
              },
            },
          }, { buffer = bufnr })
        end,
      },
    },
  },
}
