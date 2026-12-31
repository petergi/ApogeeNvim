-- Mason can auto-register every installed server, formatter or debugger, even
-- after its pack is disabled. Keep binaries on disk and gate their handlers.
local config = require "apogee.config"
if not config.managed then return {} end

local pack = config.pack
local function handlers(groups, inactive)
  return function(_, opts)
    opts.handlers = opts.handlers or {}
    for owner, names in pairs(groups) do
      if not pack(owner) then
        for _, name in ipairs(names) do
          opts.handlers[name] = inactive
        end
      end
    end
  end
end

local formatters = {
  lua = { "selene", "stylua" },
  python = { "black", "isort", "ruff_format" },
  go = { "goimports", "gomodifytags", "iferr", "impl", "gotests" },
  cs = { "csharpier" },
  markdown = { "markdownlint" },
  bash = { "shfmt", "shellcheck" },
  docker = { "hadolint" },
  biome = { "biome" },
}
if not (pack "yaml" or pack "html-css" or pack "markdown") then table.insert(formatters.markdown, "prettierd") end

local adapters =
  { python = { "python" }, go = { "delve" }, typescript = { "js" }, bash = { "bash" }, cs = { "coreclr" } }
if not (pack "rust" or pack "cpp") then adapters.rust = { "codelldb" } end

---@type LazySpec
return {
  {
    "AstroNvim/astrolsp",
    opts = handlers({
      lua = { "lua_ls", "stylua" },
      python = { "basedpyright", "pyrefly", "ty", "ruff" },
      rust = { "rust_analyzer" },
      go = { "gopls" },
      cs = { "csharp_ls" },
      cpp = { "clangd" },
      swift = { "sourcekit" },
      bash = { "bashls" },
      docker = { "docker_language_server", "dockerls" },
      helm = { "helm_ls" },
      json = { "jsonls" },
      toml = { "tombi", "taplo" },
      yaml = { "yamlls" },
      xml = { "lemminx" },
      markdown = { "marksman" },
      ["html-css"] = { "html", "cssls", "cssmodules_ls", "emmet_language_server" },
      typescript = { "vtsls", "ts_ls" },
      vue = { "vue_ls" },
      biome = { "biome" },
      graphql = { "graphql" },
      java = { "jdtls" },
      kotlin = { "kotlin_language_server" },
      sql = { "sqls" },
    }, false),
  },
  { "jay-babu/mason-null-ls.nvim", optional = true, opts = handlers(formatters, function() end) },
  { "jay-babu/mason-nvim-dap.nvim", optional = true, opts = handlers(adapters, function() end) },
}
