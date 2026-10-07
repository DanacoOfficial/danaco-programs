chrome.storage.local.get("ostatnia").then(r => { document.getElementById("o").textContent = r.ostatnia || ""; });
