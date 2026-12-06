import json
import shutil
from attributes.logging import current_time_code


def dns_filename(id):
  if not id:
    return f"ID not found"

  return f"{str(id) + '.' + str(current_time_code()) + '.json'}"

  
def write_response(data, filename):
  if not filename and not data:
    return False
    
  with open(filename, "w") as file:
    json.dump(data, file, indent=2)

    return True



def print_records(records):
  width = shutil.get_terminal_size(fallback=(80, 24)).columns
  # print(width)

  domain_width = int(width * 0.30)
  type_width = int(width * 0.15)
  ttl_width = int(width * 0.15)
  record_width = width - (domain_width + type_width + ttl_width)


  print(f'{"DOMAIN":<{domain_width}}{"TYPE":<{type_width}}{"TTL":<{ttl_width}}{"RECORD":<{record_width}}')

  for record in records:
    
    domain = record.get("domain")
    record_type = record.get("type")
    record_ttl = record.get("ttl")
    dns_record = record.get("dns_record")

    d_str = (
      (domain[: domain_width - 4] + "...")
      if len(domain) >= domain_width
      else domain
      )
  
    t_str = (
      (record_type[: type_width - 4] + "...")
      if len(record_type) >= type_width
      else record_type
      )
    
    ttl_str = str(record_ttl)
    r_str = (
      (dns_record[: record_width - 4] + "...")
      if len(dns_record) >= record_width
      else dns_record
      )
    
  
    print(f"{d_str:<{domain_width}}{t_str:<{type_width}}{ttl_str:<{ttl_width}}{r_str:<{record_width}}")


def parse(data):
  # print(data)
  status = data.get("status")
  findings = data.get("findings")
  records_data = data.get("data")
  records = records_data.get("records")
  # print(status, findings, records_data, records)
  for find in findings:
    level = find.get("level")
    # print(level)
  _dns_records = []
  for record in records:
    # print(record)
    domain = record.get("name")
    record_type = record.get("type")
    record_ttl = record.get("ttl")
    dns_record = record.get("data")
    # print(dns_record)
    # print(record_ttl)

    _dns_records.append({
      "domain": domain,
      "type": record_type,
      "ttl": record_ttl,
      "dns_record": dns_record
    })

    # print(_dns_records)
  print_records(_dns_records)

  return _dns_records



## Tests

with open('response.json', 'r') as file:
  data = json.load(file)

# parse(data)
# print(dns_filename("neq_fil"))

