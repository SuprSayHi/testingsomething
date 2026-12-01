import random
import string
import time
import requests

API_KEY = "AIzaSyDCotiRpQacvkoA3bUQxgJDz2Jr7u4zAa8"
DATABASE_URL = "https://goop-group-default-rtdb.firebaseio.com"
IDENTITY_URL = "https://identitytoolkit.googleapis.com/v1/accounts:signUp"

GAME = "onemorerun"
BOARD = "all"
TEST_NAME = "thatwashard"  # clearly a placeholder, easy to spot/remove later
TEST_SCORE = 241  # well under the ~19+15*delay cap at a few seconds' delay
DELAY_SECONDS = 15


def real_shaped_ticket_id():
    chars = string.ascii_lowercase + string.digits
    return "".join(random.choice(chars) for _ in range(10))


def sign_in_anonymously():
    resp = requests.post(
        IDENTITY_URL, params={"key": API_KEY}, json={"returnSecureToken": True}
    )
    resp.raise_for_status()
    data = resp.json()
    print(f"Signed in anonymously as uid={data['localId']}")
    return data["idToken"], data["localId"]


def create_ticket(uid, ticket_id, id_token):
    return requests.put(
        f"{DATABASE_URL}/runs/{uid}/{ticket_id}.json",
        params={"auth": id_token},
        json={"g": GAME, "st": {".sv": "timestamp"}},
    )


def lock_and_submit(uid, ticket_id, score, id_token):
    return requests.patch(
        f"{DATABASE_URL}/.json",
        params={"auth": id_token},
        json={
            f"runs/{uid}/{ticket_id}/s": score,
            f"leaderboards/{GAME}/{BOARD}/{uid}": {
                "n": TEST_NAME,
                "s": score,
                "r": ticket_id,
                "t": {".sv": "timestamp"},
            },
        },
    )


if __name__ == "__main__":
    id_token, uid = sign_in_anonymously()
    ticket_id = real_shaped_ticket_id()

    create_resp = create_ticket(uid, ticket_id, id_token)
    print(f"[{create_resp.status_code}] ticket created -> {create_resp.text}")

    if create_resp.status_code == 200:
        time.sleep(DELAY_SECONDS)
        submit_resp = lock_and_submit(uid, ticket_id, TEST_SCORE, id_token)
        print(f"[{submit_resp.status_code}] leaderboard write -> {submit_resp.text}")
        if submit_resp.status_code == 200:
            print(
                f"\n'{TEST_NAME}' (score {TEST_SCORE}) is now live on "
                f"leaderboards/{GAME}/{BOARD}, under uid={uid}."
            )
            print(
                "Remember: this will need manual removal via the Firebase "
                "console -- scripted deletes have failed every time so far."
            )
    else:
        print("Ticket creation failed -- stopping before touching the real board.")
