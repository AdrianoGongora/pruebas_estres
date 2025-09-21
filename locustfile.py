from locust import HttpUser, task, between
import uuid
import time
import json

TRUCK_ID = "e40cd7dc-0592-45e1-94c2-1fc47bc279ba"
USER_ID = "0bdc2160-0a39-4b09-ad49-781c82859fc3"
DEVICE_ID = "7fabcd2c-f30a-4535-945d-73a34eb72e83"
BASE_PATH = "/api/commands"  # No ponemos host aquí, se pasa al ejecutar

def build_payload():
    # Epoch actual
    now_epoch = int(time.time())

    # StartTime: ahora + 2 días (172800 segundos)
    start_time_epoch = now_epoch + 2 * 24 * 3600
    start_time_iso = time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(start_time_epoch))

    payload = {
        "chainedTo": str(uuid.uuid4()),
        "truckId": TRUCK_ID,
        "userId": USER_ID,
        "deviceId": DEVICE_ID,
        "name": "Transporte de carga pesada",
        "isDefferred": False,
        "startTime": start_time_iso,  # fecha 2 días después de ahora
        "commandGoalDtos": [
            {
                "name": "Entrega en almacén central",
                "expireTime": now_epoch + 3600,   # expira en 1h
                "arrivalTime": now_epoch + 1800,  # llega en 30m
            },
            {
                "name": "Recogida en fábrica",
                "expireTime": now_epoch + 7200,   # expira en 2h
                "arrivalTime": now_epoch + 5400,  # llega en 1h30m
            },
        ],
    }
    return payload


class CommandUser(HttpUser):
    wait_time = between(1, 3) 

    @task
    def create_command(self):
        headers = {"Content-Type": "application/json"}
        payload = build_payload()

        with self.client.post(
            BASE_PATH, data=json.dumps(payload), headers=headers, catch_response=True
        ) as response:
            if response.status_code not in [200, 201]:
                response.failure(f"Error {response.status_code}: {response.text}")
