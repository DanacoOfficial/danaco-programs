const { app } = require('electron');
app.whenReady().then(() => {
  console.log(JSON.stringify(process.versions, null, 2));
  app.quit();
});
