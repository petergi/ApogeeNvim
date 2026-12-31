if not require("apogee.config").pack "graphql" then return {} end

---@type LazySpec
return {
  {
    "AstroNvim/astrocore",
    ---@type AstroCoreOpts
    opts = { treesitter = { ensure_installed = { "graphql" } } },
  },
  {
    "WhoIsSethDaniel/mason-tool-installer.nvim",
    optional = true,
    opts = function(_, opts)
      opts.ensure_installed =
        require("astrocore").list_insert_unique(opts.ensure_installed, { "graphql-language-service-cli" })
    end,
  },
}
