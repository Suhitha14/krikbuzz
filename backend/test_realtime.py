
import asyncio
import json
import websockets

BASE_URL = "ws://127.0.0.1:8000/ws?matchId=1&since="
CLIENT_COUNT = 50
DISCONNECT_COUNT = 10
MISSED_DELIVERIES = 3


async def receive_balls(connection, count):
    received = []

    while len(received) < count:
        message = json.loads(await connection.recv())

        if message.get("type") == "ball":
            received.append(message["seq"])

    return received


async def main():
    connections = []
    last_sequences = []

    try:
        print("Connecting 50 clients...")

        for i in range(0, CLIENT_COUNT, 10):
            batch = await asyncio.gather(
                *[
                    websockets.connect(BASE_URL + "999999", open_timeout=30)
                    for _ in range(10)
                ]
            )

            connections.extend(batch)
            print(f"Connected: {len(connections)}/50")
            await asyncio.sleep(1)

        print("\nAll 50 clients connected!")

        # Receive one delivery on all clients to establish their last sequence.
        print("Add ONE delivery through Swagger.")

        initial_results = await asyncio.wait_for(
            asyncio.gather(
                *[receive_balls(ws, 1) for ws in connections]
            ),
            timeout=120
        )

        last_sequences = [result[-1] for result in initial_results]
        print("All clients received the initial delivery.")

        # Disconnect the last 10 clients.
        disconnected = connections[-DISCONNECT_COUNT:]
        remaining = connections[:-DISCONNECT_COUNT]

        await asyncio.gather(
            *[ws.close() for ws in disconnected]
        )

        print("\n10 clients disconnected. 40 remain connected.")
        print(f"Now add {MISSED_DELIVERIES} deliveries through Swagger.")

        # The remaining 40 clients receive the 3 deliveries.
        live_results = await asyncio.wait_for(
            asyncio.gather(
                *[receive_balls(ws, MISSED_DELIVERIES) for ws in remaining]
            ),
            timeout=300
        )

        print("40 connected clients received the 3 new deliveries.")

        # Reconnect the disconnected 10 clients using their own last sequence.
        reconnected = await asyncio.gather(
            *[
                websockets.connect(
                    BASE_URL + str(last_sequences[index]),
                    open_timeout=30
                )
                for index in range(CLIENT_COUNT - DISCONNECT_COUNT, CLIENT_COUNT)
            ]
        )

        print("\n10 clients reconnected!")

        replay_results = await asyncio.wait_for(
            asyncio.gather(
                *[receive_balls(ws, MISSED_DELIVERIES) for ws in reconnected]
            ),
            timeout=120
        )

        expected = live_results[0]

        all_live_correct = all(
            sequences == expected for sequences in live_results
        )

        all_replay_correct = all(
            sequences == expected for sequences in replay_results
        )

        print("\nExpected missed deliveries:", expected)
        print("Reconnected clients received:", replay_results)

        if all_live_correct and all_replay_correct:
            print("\nPASS: All 50 clients received all deliveries.")
            print("PASS: 10 reconnected clients recovered all missed deliveries.")
        else:
            print("\nFAIL: Delivery or replay mismatch.")

        await asyncio.gather(
            *[ws.close() for ws in reconnected],
            return_exceptions=True
        )

    except Exception as e:
        print("\nTEST ERROR:", repr(e))

    finally:
        await asyncio.gather(
            *[ws.close() for ws in connections],
            return_exceptions=True
        )


asyncio.run(main())
