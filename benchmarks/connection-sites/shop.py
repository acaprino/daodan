"""Input data for the Kiri test. Run only inside the container."""
import asyncio
import http.client
import ssl
import sys
import urllib.request

HOST = "registry.npmjs.org"


def direct():
    client = http.client.HTTPSConnection(HOST, timeout=30)
    client.request("HEAD", "/-/ping")
    client.getresponse().close()
    client.close()


def callback():
    client = http.client.HTTPSConnection(HOST, timeout=30)
    client.request("HEAD", "/-/ping")
    client.getresponse().close()
    client.close()


async def run():
    case = sys.argv[1]
    if case == "direct":
        direct()
    elif case == "callback":
        loop = asyncio.get_running_loop()
        done = loop.create_future()

        def dispatch():
            try:
                callback()
                done.set_result(None)
            except Exception as error:
                done.set_exception(error)

        loop.call_soon(dispatch)
        await done
    elif case == "library":
        request = urllib.request.Request("https://" + HOST + "/-/ping", method="HEAD")
        urllib.request.urlopen(request, timeout=30).close()
    elif case == "tls":
        _, writer = await asyncio.open_connection(HOST, 443, ssl=ssl.create_default_context())
        writer.close()
        await writer.wait_closed()


asyncio.run(asyncio.wait_for(run(), 60))
