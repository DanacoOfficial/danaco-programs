const server = Bun.serve({
  port: 0,
  fetch(req) {
    return new Response("Danaco OK");
  },
});
console.log("port:", server.port);
const odp = await fetch(`http://localhost:${server.port}/`);
console.log(await odp.text());
server.stop(true);
