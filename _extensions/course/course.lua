-- Course shortcodes. No page of the course contains a full address of the
-- repository, the website or a video: all addresses are built here from the
-- active Quarto profile (`course:` block) and from media/videos.yml.
--
--   {{< notebook notebooks/m1/M1L4.ipynb >}}  Colab, Binder, download, local
--   {{< lecture m1-1-4-1 >}}                   video (click to load), transcript, archive
--   {{< practice m1-l1-4 >}}                   practice questions from assessment/practice/<key>.yml

local function project_dir()
  if quarto.project and quarto.project.directory then
    return quarto.project.directory
  end
  return "."
end

local function exists(rel)
  local f = io.open(project_dir() .. "/" .. rel, "r")
  if f then f:close() return true end
  return false
end

local function read_yaml(rel)
  local f = io.open(project_dir() .. "/" .. rel, "r")
  if not f then return nil end
  local text = f:read("a")
  f:close()
  -- Pandoc parses a YAML metadata block; strings become Markdown inlines.
  return pandoc.read("---\n" .. text .. "\n---\n", "markdown").meta
end

local function str(x)
  if x == nil then return "" end
  return pandoc.utils.stringify(x)
end

local function cfg(meta, key)
  local c = meta["course"]
  if c == nil or c[key] == nil then
    error("course shortcode: missing 'course." .. key .. "' in the active Quarto profile")
  end
  return str(c[key])
end

local function note(text, class)
  return pandoc.Div({pandoc.Para(pandoc.Inlines(text))}, pandoc.Attr("", {class or "course-placeholder"}))
end

local function md(s)
  return pandoc.read(s, "markdown").blocks
end

-- notebook -----------------------------------------------------------------
local function notebook(args, kwargs, meta)
  local path = str(args[1])
  local local_link = "See [Setup: local installation](/setup/local.qmd) to run it on your own computer."
  if not exists(path) then
    return note({
      pandoc.Strong("Notebook in preparation."),
      pandoc.Space(),
      pandoc.Str("The tasks below describe what the notebook will contain. It will open in Google Colab, in Binder, or in a local installation.")
    })
  end
  local owner, repo, rel = cfg(meta, "gh-owner"), cfg(meta, "gh-repo"), cfg(meta, "release")
  local colab = "https://colab.research.google.com/github/" .. owner .. "/" .. repo .. "/blob/" .. rel .. "/" .. path
  local binder = cfg(meta, "binder-host") .. "/v2/gh/" .. owner .. "/" .. repo .. "/" .. rel .. "?labpath=" .. path
  local raw = "https://github.com/" .. owner .. "/" .. repo .. "/raw/" .. rel .. "/" .. path
  local blocks = md(
    "[Open in Google Colab](" .. colab .. "){.btn .btn-primary .course-btn} " ..
    "[Open in Binder (no account needed)](" .. binder .. "){.btn .btn-outline-primary .course-btn} " ..
    "[Download the notebook](" .. raw .. "){.btn .btn-outline-secondary .course-btn}\n\n" ..
    local_link)
  return pandoc.Div(blocks, pandoc.Attr("", {"course-notebook"}))
end

-- lecture ------------------------------------------------------------------
local function lecture(args, kwargs, meta)
  local key = str(args[1])
  local reg = read_yaml("media/videos.yml")
  local v = reg and reg["videos"] and reg["videos"][key]
  if v == nil then
    error("lecture shortcode: '" .. key .. "' not found in media/videos.yml")
  end
  local title, mins, yt, doi = str(v["title"]), str(v["minutes"]), str(v["youtube"]), str(v["doi"])
  local blocks = {}
  local tr = str(v["transcript"])
  local has_tr = tr ~= "" and exists(tr)
  if yt == "" then
    local msg = has_tr
      and ("Video " .. title .. ", about " .. mins .. " minutes, will be published here. Its transcript is available below.")
      or ("Video " .. title .. ", about " .. mins .. " minutes. The transcript will be published on this page together with the video.")
    table.insert(blocks, note({
      pandoc.Strong("Video in production."), pandoc.Space(), pandoc.Str(msg)
    }))
  else
    -- Click-to-load facade: no request to the video service before the click.
    -- Without JavaScript the link opens the player directly.
    local embed = "https://www.youtube-nocookie.com/embed/" .. yt .. "?autoplay=1"
    table.insert(blocks, pandoc.RawBlock("html",
      '<div class="video-facade" data-embed="' .. embed .. '" data-title="' .. title .. '">' ..
      '<a href="' .. embed .. '">Play video: ' .. title .. ' (' .. mins .. ' min). ' ..
      'The player is loaded from YouTube only after you click.</a></div>'))
  end
  local links = {}
  if has_tr then
    table.insert(blocks, pandoc.RawBlock("html", '<details class="transcript"><summary>Transcript</summary>'))
    local f = io.open(project_dir() .. "/" .. tr, "r")
    local text = f:read("a"); f:close()
    -- The transcript file starts with the video title as a level-1 heading; the lesson
    -- page already shows the title above the video, and a second <h1> would break the
    -- heading hierarchy (CLAUDE.md 7.3). Drop it.
    for i, b in ipairs(md(text)) do
      if not (i == 1 and b.t == "Header" and b.level == 1) then table.insert(blocks, b) end
    end
    table.insert(blocks, pandoc.RawBlock("html", '</details>'))
  end
  if doi ~= "" then
    for _, b in ipairs(md("Archived copy: [doi:" .. doi .. "](https://doi.org/" .. doi .. ")")) do
      table.insert(blocks, b)
    end
  end
  return pandoc.Div(blocks, pandoc.Attr("", {"course-video"}))
end

-- practice -----------------------------------------------------------------
local letters = {"A", "B", "C", "D", "E", "F"}

local function practice(args, kwargs, meta)
  local key = str(args[1])
  local rel = "assessment/practice/" .. key .. ".yml"
  local data = read_yaml(rel)
  if data == nil or data["questions"] == nil then
    return note({pandoc.Strong("Practice questions in preparation."), pandoc.Space(),
      pandoc.Str("The questions for this lesson will appear here.")})
  end
  local blocks = {}
  for i, q in ipairs(data["questions"]) do
    local stem = pandoc.Inlines({pandoc.Strong("Question " .. i .. "."), pandoc.Space()})
    stem:extend(q["stem"])
    table.insert(blocks, pandoc.Para(stem))
    local items, fb = {}, {}
    for j, o in ipairs(q["options"]) do
      local item = pandoc.Inlines({pandoc.Strong(letters[j] .. "."), pandoc.Space()})
      item:extend(o["text"])
      table.insert(items, {pandoc.Plain(item)})
      local correct = o["correct"] == true
      local f = pandoc.Inlines({pandoc.Strong(letters[j] .. (correct and " (correct)." or ".")), pandoc.Space()})
      f:extend(o["feedback"])
      table.insert(fb, {pandoc.Plain(f)})
    end
    table.insert(blocks, pandoc.BulletList(items))
    table.insert(blocks, pandoc.RawBlock("html", '<details class="cyu"><summary>Show answer and feedback</summary>'))
    table.insert(blocks, pandoc.BulletList(fb))
    table.insert(blocks, pandoc.RawBlock("html", '</details>'))
  end
  return pandoc.Div(blocks, pandoc.Attr("", {"course-practice"}))
end

return {
  ["notebook"] = notebook,
  ["lecture"] = lecture,
  ["practice"] = practice,
}
