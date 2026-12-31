if not require("apogee.config").pack "html-css" then return {} end

local filetypes = {
  "css",
  "eruby",
  "html",
  "htmldjango",
  "javascriptreact",
  "less",
  "pug",
  "sass",
  "scss",
  "typescriptreact",
  "vue",
}

---@type LazySpec
return {
  {
    "AstroNvim/astrolsp",
    ---@type AstroLSPOpts
    opts = function(_, opts)
      return vim.tbl_deep_extend("force", opts, {
        config = {
          emmet_language_server = {
            init_options = {
              --- @type boolean Defaults to `true`
              showAbbreviationSuggestions = false,
              --- @type "always" | "never" Defaults to `"always"`
              showExpandedAbbreviation = "always",
              --- @type boolean Defaults to `false`
              showSuggestionsAsSnippets = true,
            },
            filetypes = filetypes,
          },
          html = { init_options = { provideFormatter = false } },
          cssls = {
            init_options = { provideFormatter = false },
            settings = {
              css = {
                lint = {
                  unknownAtRules = "ignore",
                },
              },
              less = {
                lint = {
                  unknownAtRules = "ignore",
                },
              },
              scss = {
                validate = false,
                lint = {
                  unknownAtRules = "ignore",
                },
              },
            },
          },
        },
      })
    end,
  },
  {
    "nvim-treesitter/nvim-treesitter",
    optional = true,
    opts = function() vim.treesitter.language.register("scss", { "less", "postcss" }) end,
  },
  {
    "AstroNvim/astrocore",
    ---@type AstroCoreOpts
    opts = {
      filetypes = { extension = { pcss = "postcss", postcss = "postcss" } },
      treesitter = { ensure_installed = { "html", "css", "scss" } },
    },
  },
  {
    "WhoIsSethDaniel/mason-tool-installer.nvim",
    optional = true,
    opts = function(_, opts)
      opts.ensure_installed = require("astrocore").list_insert_unique(
        opts.ensure_installed,
        { "html-lsp", "cssmodules-language-server", "css-lsp", "emmet-language-server", "prettierd" }
      )
    end,
  },
  {
    "nvim-mini/mini.icons",
    optional = true,
    opts = {
      filetype = {
        postcss = { glyph = "󰌜", hl = "MiniIconsOrange" },
      },
    },
  },
}
