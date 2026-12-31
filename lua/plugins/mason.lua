local config = require "apogee.config"
local pack = config.pack
local tools = { "tree-sitter-cli" }
if not config.managed or pack "markdown" or pack "yaml" or pack "html-css" then table.insert(tools, "prettierd") end
if not config.managed or pack "markdown" then table.insert(tools, "markdownlint") end
if not config.managed or pack "bash" then table.insert(tools, "cronstrue") end

-- Use just the native language servers and parsers. The full community packs
-- add extra plugins, such as nvim-jdtls and sqls.nvim, outside our lockfile.
local parsers = {}
for _, item in ipairs { { "java", "jdtls" }, { "kotlin", "kotlin-language-server" }, { "sql", "sqls" } } do
  if pack(item[1]) then
    table.insert(parsers, item[1])
    table.insert(tools, item[2])
  end
end

---@type LazySpec
return {
  {
    "WhoIsSethDaniel/mason-tool-installer.nvim",
    optional = true,
    opts = function(_, opts)
      opts.ensure_installed = require("astrocore").list_insert_unique(opts.ensure_installed, tools)
    end,
  },
  {
    "AstroNvim/astrocore",
    opts = function(_, opts)
      -- AstroCore can install the CLI independently even when the installer is paused.
      if not config.auto_install then opts.treesitter.auto_install_cli = false end
      if #parsers > 0 then
        opts.treesitter.ensure_installed =
          require("astrocore").list_insert_unique(opts.treesitter.ensure_installed, parsers)
      end
    end,
  },
}
