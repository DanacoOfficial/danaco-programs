import http from "node:http";
const srv = http.createServer((req,res)=>{res.end("ok "+req.url);});
srv.listen(0, () => {
  const {port} = srv.address();
  fetch(`http://127.0.0.1:${port}/test`).then(r=>r.text()).then(t=>{
    console.log("odpowiedz:", t);
    srv.close();
  });
});
