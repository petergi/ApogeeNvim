if not require("apogee.config").pack "markdown" then return {} end

-- ApogeeNvim additions on top of the Markdown modules imported in `community.lua`:
-- `pack.markdown` (marksman), `render-markdown-nvim` and `markdown-preview-nvim`.

---@type LazySpec
return {
  {
    "iamcco/markdown-preview.nvim",
    build = function(plugin) require("apogee.preview").build(plugin) end,
  },
  {
    "AstroNvim/astrocore",
    ---@type AstroCoreOpts
    opts = {
      options = { g = { mkdp_auto_close = 0, mkdp_combine_preview = 1 } },
      treesitter = { ensure_installed = { "html", "latex" } },
    },
  },
  {
    "AstroNvim/astrolsp",
    ---@type AstroLSPOpts
    opts = {
      ---@diagnostic disable: missing-fields
      config = {
        marksman = {
          on_attach = function(_, bufnr)
            require("astrocore").set_mappings({
              n = {
                ["<Leader>lz"] = { "<Cmd>MarkdownPreview<CR>", desc = "Markdown Start Preview" },
                ["<Leader>lZ"] = { "<Cmd>MarkdownPreviewStop<CR>", desc = "Markdown Stop Preview" },
                ["<Leader>lp"] = { "<Cmd>PasteImage<CR>", desc = "Paste image from system clipboard" },
              },
              x = {
                ["<Leader>lt"] = { [[:'<,'>MakeTable! \t<CR>]], desc = "Markdown tab-separated text to table" },
              },
            }, { buffer = bufnr })
          end,
        },
      },
    },
  },
  {
    "MeanderingProgrammer/render-markdown.nvim",
    opts = { bullet = { right_pad = 1 } },
  },
  {
    "HakonHarnes/img-clip.nvim",
    cmd = { "PasteImage", "ImgClipDebug", "ImgClipConfig" },
    opts = {
      default = {
        prompt_for_file_name = false,
        embed_image_as_base64 = false,
        drag_and_drop = { enabled = true, insert_mode = true },
        use_absolute_path = false,
        relative_to_current_file = true,
        show_dir_path_in_prompt = true,
        dir_path = "assets/imgs/",
      },
    },
  },
  {
    "mattn/vim-maketable",
    cmd = "MakeTable",
  },
}
