# Campus-IQ RAG API and Colab ingestion

## Protected endpoints

- `POST /rag/ask` accepts an authenticated user's question and optional filters: `regulation`, `academic_year`, `department`, `college`, and `source_document`.
- `POST /rag/admin/documents` accepts PDF multipart uploads and is restricted to admins. Supply optional form fields `regulation`, `academic_year`, `department`, and `college` to tag every uploaded PDF.

Non-admin queries are automatically scoped to their own department and college, while general documents with no department/college tag remain visible. The API only returns citations resolved to chunks retrieved from the database. Retrieval defaults to a cosine similarity threshold of `0.42`; tune `RAG_MIN_SIMILARITY` using representative questions before production use.

## Ingest a Google Drive folder from Colab

Use Colab to mount Drive and stage PDFs for bulk ingestion, then upload them through the protected backend endpoint. The backend performs PDF extraction and embedding with the same model used for questions, keeping document and query vectors in the same embedding space. The backend must be reachable from Colab over HTTPS; `localhost` on Colab is not the developer's machine.

```python
from google.colab import drive, userdata
from pathlib import Path
import requests

drive.mount("/content/drive")

api_base = "https://YOUR-HTTPS-BACKEND"
admin_token = userdata.get("CAMPUS_IQ_ADMIN_TOKEN")
folder = Path("/content/drive/MyDrive/Campus-IQ/regulations")
headers = {"Authorization": f"Bearer {admin_token}"}

for pdf_path in folder.rglob("*.pdf"):
    with pdf_path.open("rb") as pdf_file:
        response = requests.post(
            f"{api_base}/rag/admin/documents",
            headers=headers,
            data={
                "regulation": "R23",
                "academic_year": "2023-24",
                "department": "CSE",
                "college": "YOUR-COLLEGE",
            },
            files={"files": (pdf_path.name, pdf_file, "application/pdf")},
            timeout=300,
        )
    response.raise_for_status()
    print(response.json())
```

Store the admin token in Colab Secrets; do not put tokens in the notebook. For a production Drive workflow, use a least-privilege Google service account or OAuth flow and keep Drive credentials outside this repository. The current API supports authenticated upload from Colab; it does not poll Drive automatically.
