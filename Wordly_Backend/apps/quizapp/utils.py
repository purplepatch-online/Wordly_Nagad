import uuid
def generated_ref_code():
    code = str(uuid.uuid()).replace("_", "")[:12]
    return code