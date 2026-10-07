// Skrypt blokujący renderowanie: ~600 ms ciężkiej pracy na głównym wątku (TBT).
(function () { const t = Date.now(); let x = 0; while (Date.now() - t < 600) { x += Math.sqrt(x + 1); } window.__x = x; })();
function zamow() { alert('Zamówiono'); }
