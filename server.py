import os, time, uuid, threading
import urllib.request, urllib.error
from datetime import datetime, timezone
import socket
import json
from attributes.logging import log, current_time_code
from connections import Connections


HOST = "0.0.0.0"
PORT = 1101
JAVA_URL = "http://127.0.0.1:1200/register"
REGISTER_TOKEN = os.environ.get("REGISTER_TOKEN")
connections = Connections()

def write_request(message):
  current_time = current_time_code()
  filename = "request_" + str(current_time) + "_" + uuid.uuid4().hex[:8] + ".txt"   # unique, even in the same second
  with open(filename, "w", encoding="utf-8") as file:
    file.write(message)

  return filename


def read_message(sock, max_bytes=65536):
  """
  TCP can deliver one message in several pieces, so keep reading until it is complete:
  a JSON message from register_conn.py ends with "\\n", an HTTP request ends with a blank line.
  """
  data = b""
  while len(data) < max_bytes:
    chunk = sock.recv(4096)
    if not chunk:                      # the client closed the connection
      break
    data += chunk
    if data.endswith(b"\n") or b"\r\n\r\n" in data:
      break
  return data


def send_registration(domain, service_host, service_port):
  """
  Sends one registration to the Java endpoint, which saves it in PostgreSQL.
  Runs in a background thread. Retries on 503 or no answer, with the SAME
  registration_id, so the database never gets a duplicate row.
  """
  payload = {
    "registration_id": str(uuid.uuid4()),          # created ONCE, reused on retries
    "domain": domain,
    "service_host": service_host,
    "service_port": service_port,
    "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
  }
  body = json.dumps(payload).encode()

  for attempt in range(3):
    req = urllib.request.Request(JAVA_URL, data=body, method="POST", headers={
      "Content-Type": "application/json",
      "Authorization": f"Bearer {REGISTER_TOKEN}",
    })
    try:
      with urllib.request.urlopen(req, timeout=3) as resp:
        log(f"Registration sent: {resp.status} {resp.read().decode()}")
        return
    except urllib.error.HTTPError as e:
      if e.code != 503:                            # 400/401/413: our mistake, retry won't help
        log(f"Registration rejected: {e.code} {e.read().decode()}")
        return
      log("Database busy, retrying...")
    except (urllib.error.URLError, TimeoutError) as e:
      log(f"Java not reachable ({e}), retrying...")
    time.sleep(2)

  log("Registration NOT saved after 3 tries")


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(5)

log(f"Listening in port {PORT} ...")

while True:
  try:
    client_sock, client_address = server.accept()
    log(f"{client_address} Connected!")
    client_sock.settimeout(10)    # give up on a silent client after 10 seconds

    while True:
      try:
        data = read_message(client_sock)
        print(data)
        if not data:
          log(f"[-] Client {client_address} Connection Closed!")
          break
          
        log(f"Message: {data.decode()}")
        raw_request = data.decode()
        try:
          request = json.loads(raw_request)
        except json.JSONDecodeError:
          request = None        # not JSON → a normal HTTP visit
        # register_conn.py sends a list: [dns records..., {"request_type": "register", ...}]
        registration = None
        if isinstance(request, list):
          for item in request:
            if isinstance(item, dict) and item.get("request_type") == "register":
              registration = item

        if registration:
          log(f"Registration received for {registration.get('domain')}")
          threading.Thread(
            target=send_registration,
            args=(registration.get("domain"),
                  registration.get("service_host"),
                  registration.get("service_port")),
            daemon=True,
          ).start()
          client_sock.sendall(b"Registration received!")
          break

          
        file = write_request(data.decode())
        log(f"Request Saved with file named {file}")
        log(f"Sender Address: {client_sock.getpeername()}")
        log(f"Is blocking: {client_sock.getblocking()}")

        # client_sock.sendall(b"Message recieved successfully!")
        response = "HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nServer: OpenSource Web Server\r\n\r\nHello from Tailscale Edge Server!"
        client_sock.sendall(response.encode())
        log(f"Response Successfully Send to the {client_address}")
        print("Active Connnections:", connections.connections)

        break

      except Exception as e:
        print(f"Communication Error: {e}")  
        break

    client_sock.close()
    print(connections.connections)
    log("[-] Socket Recycled. Waiting for brand new connection...")
    
  except KeyboardInterrupt:
    log(f"\n[-] Shutting down the Edge Server Cleanly.")
    break

  except Exception as main_error:
    print(f"\n[-] Critical Problem: {main_error}")


server.close()

