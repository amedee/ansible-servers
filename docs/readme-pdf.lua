function RawBlock(block)
  if block.format == "html" and block.text == "<!-- pandoc-page-break -->" then
    return pandoc.RawBlock("latex", "\\clearpage")
  end
end

local function github_url(target)
  if target:match("^%a[%w+%.%-]*:") or
    target:match("^//") or
    target:match("^/") then
    return target
  end

  local path = target:match("^[^?#]*")
  if path == "" then
    return target
  end

  local suffix = target:sub(#path + 1)
  local segments = {}
  for segment in path:gmatch("[^/]+") do
    if segment == ".." then
      if #segments == 0 then
        return target
      end
      table.remove(segments)
    elseif segment ~= "." then
      table.insert(segments, segment)
    end
  end

  local repository_path = table.concat(segments, "/")
  local is_directory = repository_path == "" or path:match("/$") ~= nil
  if not is_directory then
    is_directory = pcall(pandoc.system.list_directory, repository_path)
  end

  local kind = is_directory and "tree" or "blob"
  local base = "https://github.com/amedee/ansible-servers/" .. kind .. "/main"
  if repository_path ~= "" then
    base = base .. "/" .. repository_path
  end
  return base .. suffix
end

function Link(link)
  local target = github_url(link.target)
  if link.target:lower():match("%.mp4$") then
    return pandoc.Link("Watch the video online", target)
  elseif target ~= link.target then
    return pandoc.Link(link.content, target, link.title, link.attr)
  end
end
