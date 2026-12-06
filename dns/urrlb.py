import requests
import json
from attributes.logging import log
from attr import write_response, parse, dns_filename
import attributes.ssid as ssid


ssid = ssid

path = "https://thenetworkery.com/api/v1/dns-lookup"
domain = "abc.com"
type = "ALL"

# response = requests.get(path, params={"name": domain, "type": type}, timeout=30)
# response.raise_for_status()

# parse(response.json())

class DNS:
  def __init__(self):
    pass

  def check_dns(self, path: str, domain: str, type: str, timeout: int = 20):
    if not path:
      return {"status": "bad", "message": "Path not found!"}

    if not domain:
      return {"status": "bad", "message": "Domain not found!"}

    if not type:
      return {"status": "bad", "message": "Path not found!"}
  
    try:
      res = requests.get(path, params={"name": domain, "type": type}, timeout=timeout)
      if res:
        json_response = res.json()
        parsed_json = parse(json_response)

        ssid_key = ssid.generate_key(bits=240)
        log(ssid_key)

        dns_save_filename = dns_filename(ssid_key)        
        # if dns_save_filename:
        #   log(dns_save_filename)

        is_response_saved = write_response(parsed_json, dns_save_filename)
        if is_response_saved:
          log(f"{dns_save_filename} Saved Successfully!")

        return parsed_json

    except Exception as e:
      print(e)
      return e


dns = DNS()

dns.check_dns(path, domain, type)
