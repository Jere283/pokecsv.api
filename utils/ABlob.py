import os
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient, generate_blob_sas, BlobSasPermissions
from datetime import datetime, timedelta

load_dotenv()

AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_SAK")
AZURE_STORAGE_CONTAINER = os.getenv("AZURE_STORAGE_CONTAINER")

class ABlob:
    def __init__(self):
        self.blob_service_client = BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING)
        self.container_client = self.blob_service_client.get_container_client(AZURE_STORAGE_CONTAINER)

    def generate_sas(self, id: int):
        blob_name = f"poke_report_{id}.csv"
        sas_token = generate_blob_sas(
            account_name=self.blob_service_client.account_name,
            container_name=AZURE_STORAGE_CONTAINER,
            blob_name=blob_name,
            account_key=self.blob_service_client.credential.account_key,
            permission=BlobSasPermissions(read=True),
            expiry=datetime.utcnow() + timedelta(hours=1)
        )
        return sas_token
    
    def delete_blob(self, id: int):
        blob_name = f"poke_report_{id}.csv"
        self.container_client.delete_blob(blob_name)
        return True
    
    def blob_exists(self, id: int):
        blob_name = f"poke_report_{id}.csv"
        blob_client = self.container_client.get_blob_client(blob_name)
        return blob_client.exists()
    
    
if __name__ == "__main__":
    blob = ABlob()
    sas_token = blob.generate_sas(id=1)  # Replace with an actual blob ID if needed
    url = f"https://{blob.blob_service_client.account_name}.blob.core.windows.net/{AZURE_STORAGE_CONTAINER}/poke_report_1.csv?{sas_token}"
    
    print("Generated SAS URL:")
    print(url)