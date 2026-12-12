from attributes.logging import log
from ping import Ping
from dns.urrlb import DNS
import socket
import json
import ssl
import subprocess


EDGE_HOST = "PUT YOUR FUNNEL ADDRESS"
EDGE_PORT = 443

HOST = "127.0.0.1"
PORT = 14442

domain: str = "abc.com"
ping = Ping()
dns = DNS()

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
    secure_client.settimeout(timeout)
    secure_client.connect((EDGE_HOST, EDGE_PORT))
    
    log(f"Successfully Connected to the '{EDGE_HOST}'!")

    return secure_client

  except Exception as e:
    log(e)
  

def send_request(secure_socket, request):
  try:
    log(f"Sending Request to the Server...")
    parsed_request = request.decode()
    # parsed_request = json.dumps(parsed_request, indent=2)
    print(isinstance(parsed_request, list))
    
    # for req in parsed_request:
    #   print(req)
      
    secure_socket.sendall(request)
    log(f"Successfully Send!")
    response = secure_socket.recv(8192)
    if response:
      log(f"{response.decode()}")
    return True

  except Exception as e:
    print(e)


def check_DNS():
  global domain
  log(f"Checking DNS...")
  # print()
  dns_records = dns.check_dns(domain)
  log(f"DNS Recieved Successfully!")
  # print()
  return dns_records
  


registration = {"request_type": "register", "domain": "xyz.com", "service_host": HOST, "service_port": PORT}
# print(payload)
is_connected = ping.check_ping(EDGE_HOST)
if is_connected:
  secure_socket = open_connection(HOST, PORT, EDGE_HOST, EDGE_PORT)
  
  dns_records = check_DNS()
  # print(dns_records)
  dns_records.append(registration)
  # print(dns_records)
  print(secure_socket)
  payload = (json.dumps(dns_records) + "\n").encode()
  # print(payload)
  send_request(secure_socket, payload)


