-- Ready-made modules from AstroCommunity: https://github.com/AstroNvim/astrocommunity
-- They load before lua/plugins/, so a file there can change what a module sets up.

local pack = require("apogee.config").pack
local parsers_before_helm

---@type LazySpec
return {
  "AstroNvim/astrocommunity",

  -- Language packs
  pack "lua" and { import = "astrocommunity.pack.lua" } or {},
  pack "rust" and { import = "astrocommunity.pack.rust" } or {},
  pack "python" and { import = "astrocommunity.pack.python" } or {},
  pack "go" and { import = "astrocommunity.pack.go" } or {},
  pack "cpp" and { import = "astrocommunity.pack.cpp" } or {},
  pack "swift" and { import = "astrocommunity.pack.swift" } or {},
  pack "bash" and { import = "astrocommunity.pack.bash" } or {},
  -- TypeScript and Vue share this import. Keep its lazy Neo-tree integration
  -- but use vim.nonnil until AstroCommunity replaces vim.F.if_nil.
  (pack "typescript" or pack "vue") and {
    name = "astrocommunity.lsp.nvim-lsp-file-operations",
    import = function()
      local spec = vim.deepcopy(require "astrocommunity.lsp.nvim-lsp-file-operations")
      spec.dependencies.opts = function(_, opts)
        local ops = require("astrocore").plugin_opts("nvim-lsp-file-operations").operations or {}
        local flags = opts.config["*"].capabilities.workspace.fileOperations
        for _, event in ipairs { "willRename", "didRename", "willCreate", "didCreate", "willDelete", "didDelete" } do
          flags[event] = vim.nonnil(ops[event .. "Files"], true)
        end
      end
      return spec
    end,
  } or {},
  pack "typescript" and { import = "astrocommunity.pack.typescript" } or {},
  pack "vue" and { import = "astrocommunity.pack.vue" } or {},
  pack "biome" and { import = "astrocommunity.pack.biome" } or {},
  pack "json" and { import = "astrocommunity.pack.json" } or {},
  pack "yaml" and { import = "astrocommunity.pack.yaml" } or {},
  pack "toml" and { import = "astrocommunity.pack.toml" } or {},
  pack "xml" and { import = "astrocommunity.pack.xml" } or {},
  pack "markdown" and { import = "astrocommunity.pack.markdown" } or {},
  pack "docker" and { import = "astrocommunity.pack.docker" } or {},
  -- The Helm pack replaces the parser list when it merges its filetype rules.
  -- Keep the defaults and language packs, including their order.
  pack "helm" and {
    "AstroNvim/astrocore",
    opts = function(_, opts) parsers_before_helm = opts.treesitter.ensure_installed end,
  } or {},
  pack "helm" and { import = "astrocommunity.pack.helm" } or {},
  pack "helm" and {
    "AstroNvim/astrocore",
    opts = function(_, opts)
      opts.treesitter.ensure_installed =
        require("astrocore").list_insert_unique(parsers_before_helm, opts.treesitter.ensure_installed)
    end,
  } or {},

  -- Markdown
  pack "markdown" and { import = "astrocommunity.markdown-and-latex.render-markdown-nvim" } or {},
  pack "markdown" and { import = "astrocommunity.markdown-and-latex.markdown-preview-nvim" } or {},

  -- Testing
  { import = "astrocommunity.test.neotest" },

  -- Git and Docker
  pack "docker" and { import = "astrocommunity.docker.lazydocker" } or {},
  { import = "astrocommunity.git.diffview-nvim" },
  { import = "astrocommunity.git.gitgraph-nvim" },

  -- Recipes
  require("apogee.config").ai and { import = "astrocommunity.recipes.ai" } or {},
  { import = "astrocommunity.recipes.vscode" },
  { import = "astrocommunity.recipes.neovide" },

  -- Colorschemes
  { import = "astrocommunity.colorscheme.catppuccin" },
  { import = "astrocommunity.colorscheme.rose-pine" },

  -- Editing support
  { import = "astrocommunity.workflow.precognition-nvim" },
  { import = "astrocommunity.editing-support.nvim-regexplainer" },
  { import = "astrocommunity.editing-support.suda-vim" },
  { import = "astrocommunity.editing-support.rainbow-delimiters-nvim" },
  { import = "astrocommunity.editing-support.true-zen-nvim" },
  { import = "astrocommunity.editing-support.ultimate-autopair-nvim" },
  { import = "astrocommunity.editing-support.todo-comments-nvim" },
  { import = "astrocommunity.editing-support.vim-visual-multi" },
}
