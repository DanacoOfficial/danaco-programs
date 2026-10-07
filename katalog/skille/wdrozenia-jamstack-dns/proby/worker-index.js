export default {
  async fetch(request) {
    const url = new URL(request.url);
    return new Response("Czesc z Workera Nexus! sciezka=" + url.pathname);
  },
};
