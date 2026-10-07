from odfdo import Document, Paragraph, Style

doc = Document("text")
styl = Style("text", name="Pogrubiony", bold=True, color="#1a2b6d")
doc.insert_style(styl, automatic=True)
akapit = Paragraph("Wazny tekst Danaco")
akapit.style = "Pogrubiony"
doc.body.append(akapit)
doc.save("stylizowany.odt")

doc2 = Document("stylizowany.odt")
p = doc2.body.paragraphs[0]
print("tekst:", p.text, "styl:", p.style)
