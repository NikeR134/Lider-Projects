import asyncio
import json


connections = {}


def add_connection(user_id):
    queue = asyncio.Queue()

    if user_id not in connections:
        connections[user_id] = []

    connections[user_id].append(queue)
    print('SSE CONNECT:', user_id, len(connections[user_id]))

    return queue


def remove_connection(user_id, queue):
    if user_id in connections:
        if queue in connections[user_id]:
            connections[user_id].remove(queue)


async def send_notification(user_id, data):
    if user_id not in connections:
        return

    message = json.dumps(data, ensure_ascii=False)

    for queue in connections[user_id]:
        print('SSE SEND:', user_id, message)
        await queue.put(message)
