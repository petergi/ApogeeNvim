-- Limit language servers to the files they can handle.
---@type LazySpec
return {
  "AstroNvim/astrolsp",
  opts = {
    config = {
      -- The Bash pack adds Zsh, but ShellCheck rejects valid Zsh scripts.
      bashls = { filetypes = { "sh", "bash" } },
      -- Leave C and C++ to clangd.
      sourcekit = { filetypes = { "swift", "objc", "objcpp" } },
      -- Without an Angular or Nx workspace, this also starts on plain HTML and TypeScript.
      angularls = { workspace_required = true },
    },
  },
}
