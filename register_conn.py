from logging import log
from ping import Ping
import socket
import json
import ssl
import subprocess


EDGE_HOST = "YOUR_FUNNEL_ADDRESS"
EDGE_PORT = 443

HOST = "127.0.0.1"
PORT = 14442

ping = Ping()

def open_connection(SERVICE_HOST, SERVICE_PORT, EDGE_HOST, EDGE_PORT, timeout: int = 30):
  raw_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  raw_client.settimeout(timeout)

  sock_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
  sock_client.settimeout(timeout)

  log(f"Client Binding to the {SERVICE_HOST}:{SERVICE_PORT}...")
  sock_client.bind((SERVICE_HOST, SERVICE_PORT))
  log(f"Client Bind {SERVICE_HOST}:{SERVICE_PORT}!")

  context = ssl.create_default_context()
  secure_client = context.wrap_socket(raw_client, server_hostname=EDGE_HOST)

  log(f"Connecting to the '{EDGE_HOST}'...")
  try:
    secure_client.connect((EDGE_HOST, EDGE_PORT))
    log(f"Successfully Connected to the '{EDGE_HOST}'!")

    return secure_client

  except Exception as e:
    log(e)
  

def send_request(secure_socket, request):
  try:
    log(f"Sending Request to the Server...")
    print(request)
    secure_socket.sendall(request)
    log(f"Successfully Send!")
    response = secure_socket.recv(8192)
    if response:
      log(f"{response.decode()}")
    return True

  except Exception as e:
    print(e)


registration = {"type": "register", "domain": "xyz.com"}
payload = (json.dumps(registration) + "\n").encode()
# print(payload)
is_connected = ping.check_ping(EDGE_HOST)
if is_connected:
  secure_socket = open_connection(HOST, PORT, EDGE_HOST, EDGE_PORT)
  print(secure_socket)
  send_request(secure_socket, payload)


