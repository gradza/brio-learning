const http = require("http");

const PORT = 3000;

const server = http.createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
  res.end("Halo dari Docker\n");
});

server.listen(PORT, () => {
  console.log(`Server jalan di port ${PORT}`);
});
