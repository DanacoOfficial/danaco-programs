function Header(el)
  if el.level == 2 then
    el.content = {pandoc.Strong(el.content)}
  end
  return el
end
