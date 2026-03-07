from src.model.recording import Recording
from src.model.compliance_request import ComplianceRequest
from ai.client_factory import get_client
import os
from dotenv import load_dotenv
load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME")



system_prompt = """
You are a compliance builder. You are given a recording of a call and you need to build a compliance request.
"""



def compliance_builder(recording: Recording) -> ComplianceRequest:

    dict_data = {
        "patient_timezone": recording.patient_timezone,
        "phone_number": recording.patient_phone,
    }

    client = get_client()
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents= f"""
        {system_prompt}
        {recording.model_dump_json()}
        """,
        config= {
            "response_mime_type": "application/json",
            "response_json_schema": ComplianceRequest.model_json_schema(),
        }
    )
    
    return ComplianceRequest.model_validate_json(response.text)