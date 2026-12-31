if not require("apogee.config").pack "cs" then return {} end

-- C# / .NET support. This follows `astrocommunity.pack.cs` but is written out
-- here because the distribution handles two things differently:
--
-- * Discover netcoredbg on PATH so Apple Silicon can use the ARM64 build.
--   See docs/languages/DOTNET.md for prerequisites.
-- * Its test adapter, neotest-dotnet, is unmaintained and fails on current
--   Neovim; neotest-vstest replaces it.

local function setup_coreclr()
  local command = vim.fn.exepath "netcoredbg"
  if command == "" then return end
  local dap = require "dap"
  if dap.adapters.coreclr then return end
  dap.adapters.coreclr = { type = "executable", command = command, args = { "--interpreter=vscode" } }
  local launch = {
    type = "coreclr",
    name = "NetCoreDbg: Launch",
    request = "launch",
    cwd = "${workspaceFolder}",
    program = function() return vim.fn.input("Path to dll: ", vim.fn.getcwd() .. "/bin/Debug/", "file") end,
  }
  for _, ft in ipairs { "cs", "fsharp", "vb" } do
    dap.configurations[ft] = dap.configurations[ft] or { launch }
  end
end

---@type LazySpec
return {
  {
    "AstroNvim/astrocore",
    ---@type AstroCoreOpts
    opts = {
      treesitter = { ensure_installed = { "c_sharp" } },
      autocmds = {
        dotnet_debugger = {
          {
            event = "FileType",
            pattern = { "cs", "fsharp", "vb" },
            desc = "Register the netcoredbg adapter for .NET buffers",
            callback = setup_coreclr,
          },
        },
      },
    },
  },
  {
    "jay-babu/mason-null-ls.nvim",
    optional = true,
    opts = function(_, opts)
      opts.ensure_installed = require("astrocore").list_insert_unique(opts.ensure_installed, { "csharpier" })
      -- Mason also registers clang-format for C#. Keep it for the other languages.
      opts.handlers.clang_format = function()
        local null_ls = require "null-ls"
        null_ls.register(null_ls.builtins.formatting.clang_format.with { disabled_filetypes = { "cs" } })
      end
    end,
  },
  {
    "mason-org/mason-lspconfig.nvim",
    optional = true,
    opts = function(_, opts)
      opts.ensure_installed = require("astrocore").list_insert_unique(opts.ensure_installed, { "csharp_ls" })
    end,
  },
  {
    "WhoIsSethDaniel/mason-tool-installer.nvim",
    optional = true,
    opts = function(_, opts)
      opts.ensure_installed =
        require("astrocore").list_insert_unique(opts.ensure_installed, { "csharp-language-server", "csharpier" })
    end,
  },
  -- CSharpier handles formatting. Running Roslyn afterward can time out as the solution opens.
  {
    "AstroNvim/astrolsp",
    opts = function(_, opts)
      opts.formatting.disabled = require("astrocore").list_insert_unique(opts.formatting.disabled, { "csharp_ls" })
    end,
  },
  -- Go-to-definition into decompiled framework and package sources.
  {
    "Decodetalkers/csharpls-extended-lsp.nvim",
    dependencies = {
      {
        "AstroNvim/astrolsp",
        opts = {
          handlers = {
            csharp_ls = function(server)
              vim.lsp.enable(server)
              require("csharpls_extended").buf_read_cmd_bind()
            end,
          },
        },
      },
    },
  },
  {
    "nvim-neotest/neotest",
    optional = true,
    dependencies = {
      {
        "nsidorenco/neotest-vstest",
        -- Must be set before the adapter is required: debug tests with the
        -- adapter registered above.
        init = function() vim.g.neotest_vstest = { dap_settings = { type = "coreclr" } } end,
      },
    },
    opts = function(_, opts)
      opts.adapters = opts.adapters or {}
      table.insert(opts.adapters, require "neotest-vstest")
    end,
  },
}
