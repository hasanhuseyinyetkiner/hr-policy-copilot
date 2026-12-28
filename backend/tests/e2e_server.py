"""Tell Playwright which loopback port this API owns once startup succeeds."""

from socket import socket

import uvicorn


class TestServer(uvicorn.Server):
    async def startup(self, sockets: list[socket] | None = None) -> None:
        await super().startup(sockets)
        if self.started:
            port = self.servers[0].sockets[0].getsockname()[1]
            print(f"API_READY:{port}", flush=True)


if __name__ == "__main__":
    TestServer(uvicorn.Config("app.main:app", host="127.0.0.1", port=0)).run()
